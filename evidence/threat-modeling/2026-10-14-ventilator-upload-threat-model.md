# HCP 医疗云平台：呼吸机上传链路安全威胁建模专项分析报告

- **分析对象**：呼吸机数据上传链路（含 Netty 实时流、PKI 凭证分发、SD 卡离线上传、运维管理控制面）
- **涉及服务**：`hcp-breathe-netty`、`hcp-breathe`、`hcp-common-core`
- **基准资产**：`hcp/docs/security/threat-model/threat-model.json`
- **生成时间**：2026-10-14

---

## 一、 呼吸机上传链路全景架构与信任边界

当前呼吸机上传链路包含 **3 条主要数据通道**（实时 TCP 流式通道、PKI 凭据下发通道、离线 SD 卡导入通道）及 **1 条控制运维面**：

```mermaid
flowchart LR
    subgraph UntrustedZone["外部不受信网络 (Untrusted Zone)"]
        ActorDevice["呼吸机物理设备\n(Ventilator IoT)"]
        ActorUser["医护 / 患者客户端\n(Web / App / SD)"]
        Attacker["中间人 / 恶意攻击者\n(MitM / Attacker)"]
    end

    subgraph EdgeZone["接入边缘域 (DMZ / Netty Ingress)"]
        NettyVerify["hcp-breathe-netty\nWifiBreathingVerifyHandler\n(:8089)"]
        NettyResult["hcp-breathe-netty\nBreatheResultDataHandler\n(:8088)"]
        NettyCert["hcp-breathe-netty\nBreatheCertCommandHandler\n(CERT CMD)"]
    end

    subgraph CoreZone["核心消息总线与领域服务 (Core Zone)"]
        KafkaMQ[("Kafka 消息队列\n(CURE/EVENT/RESULT)")]
        BreatheConsumer["hcp-breathe\nBreatheWifiDataConsumer"]
        SdConsumer["hcp-breathe\nMqBreatheSdFileRecordSmgConsumer"]
        BreatheCtrl["hcp-breathe\nBreatheDeviceDataController"]
    end

    subgraph DataZone["数据持久层 (Data Zone)"]
        MongoDb[("MongoDB\n(秒级/分级分片集合)")]
        MySqlDb[("MySQL\n(病历与统计结果)")]
        MinIOOss[("MinIO / 阿里云 OSS\n(归档包 / SD日包)")]
        RedisCache[("Redis 集群\n(在线状态 / 动态Token)")]
    end

    ActorDevice --"TB-01: TCP 明文 (P/D/S/T/E) [DF-01]"--> NettyVerify
    ActorDevice --"TB-01: TCP 静态Key AES-CTR (RSTDT) [DF-02]"--> NettyResult
    ActorDevice --"TB-01: TCP 凭SN换取私钥 (0x03) [DF-03]"--> NettyCert
    ActorUser --"TB-20: HTTP SD卡压缩包 [DF-22]"--> SdConsumer
    ActorUser --"TB-20: DELETE /delResetBreatheData [DF-23]"--> BreatheCtrl

    NettyVerify --"TB-03: Kafka 投递"--> KafkaMQ
    NettyResult --"TB-03: Kafka 投递"--> KafkaMQ
    NettyCert --"TB-04: 凭据存取"--> RedisCache

    KafkaMQ --"TB-21: 批量拉取"--> BreatheConsumer
    BreatheConsumer --"TB-22"--> MongoDb
    BreatheConsumer --"TB-22"--> MySqlDb
    SdConsumer --"TB-24: ZipUtil.unzip"--> MinIOOss
    BreatheCtrl --"TB-22: 物理擦除"--> MongoDb
```

### 关键信任边界 (Trust Boundaries)
- **TB-01（设备 ↔ Netty 边缘）**：外部物理物联网设备跨越公网与云端边缘建立的长连接，为**最高风险暴露面**。
- **TB-03（Netty ↔ Kafka 消息总线）**：接入网关将解析后的体征报文写入内部 Kafka 消息流。
- **TB-20（外部请求 ↔ 呼吸微服务 HTTP）**：Web/App 经网关直接进入 `hcp-breathe` 的业务接口。
- **TB-21（Kafka ↔ 呼吸消费进程）**：核心医疗数据入库处理边界，默认信任上游 Kafka 载荷。
- **TB-24（OSS/MinIO ↔ 本地文件解压）**：文件落盘与解压解析边界。

---

## 二、 核心攻击面与源码级事实证据 (Attack Surfaces & Code Evidence)

### 1. 实时 TCP 报文传输通道（DF-01：`P/D/S/T/E` 帧）
- **实现位置**：[`WifiBreathingVerifyHandler.java:130-240`](file:///D:/ai_flow_space/hcp/hcp-breathe-netty/hcp-breathe-netty-biz/src/main/java/com/kscloud/hcp/breathenetty/handler/in/WifiBreathingVerifyHandler.java#L130-L240)
- **通道机制**：设备通过原始 TCP 发送逗号分割的明文字符串：`instruct,deviceNo,timestamp,...`。
- **现存缺陷**：
  - **无传输加密**：[`WifiBreathSocketChannelInitializer.java:45-65`](file:///D:/ai_flow_space/hcp/hcp-breathe-netty/hcp-breathe-netty-biz/src/main/java/com/kscloud/hcp/breathenetty/init/WifiBreathSocketChannelInitializer.java#L45-L65) 的 Channel Pipeline 中**完全未挂载 `SslHandler`**，公网明文传输体征波形。
  - **仅校验 SN 长度**：`validateCommandParameters` 仅简单校验 `deviceNo` 长度在 10~20 位之间、`timestamp` 在 10~13 位之间。
  - **无设备鉴权与防重放**：无设备独有秘钥、无签名、无 Nonce 随机数，任意攻击者只要连接该 TCP 端口即可伪造任意设备的实时治疗数据并投递至 Kafka。

### 2. RSTDT 治疗结果集上报通道（DF-02：`RSTDT` 帧）
- **实现位置**：[`BreatheResultDataHandler.java:70-150`](file:///D:/ai_flow_space/hcp/hcp-breathe-netty/hcp-breathe-netty-biz/src/main/java/com/kscloud/hcp/breathenetty/handler/in/BreatheResultDataHandler.java#L70-L150) 与 [`BreathByteBufUtils.java:230-280`](file:///D:/ai_flow_space/hcp/hcp-breathe-netty/hcp-breathe-netty-api/src/main/java/com/kscloud/hcp/breathenetty/util/BreathByteBufUtils.java#L230-L280)
- **通道机制**：上报经过加密的治疗结果二进制包（包含潮气量、呼吸模式、AHI 等参数）。
- **现存缺陷**：
  - **硬编码全局固定密钥与 IV**：解密方法调用 `AesUtil.decryptCTRByte`，其使用的 Key 为常量 `DEFAULT_KEY = "1259632153695615"`，IV 为 `VIPARA = "1269571569321021"`（见 [`AesUtil.java:20-80`](file:///D:/ai_flow_space/hcp/hcp-common/hcp-common-core/src/main/java/com/kscloud/hcp/common/core/util/AesUtil.java#L20-L80)）。
  - **缺乏带密消息完整性校验**：仅使用简单的累加校验和（`calChecksum`），攻击者利用固件逆向获取固定密钥后，可随意修改或重放 RSTDT 报文，直接污染正式电子病历。

### 3. 设备 PKI 私钥与动态凭证下发通道（DF-03：`COMMAND_CERT`）
- **实现位置**：[`BreatheCertCommandHandler.java:51-165`](file:///D:/ai_flow_space/hcp/hcp-breathe-netty/hcp-breathe-netty-biz/src/main/java/com/kscloud/hcp/breathenetty/handler/in/BreatheCertCommandHandler.java#L51-L165)
- **通道机制**：支持设备通过子命令请求 Root CA (`0x01`)、设备证书 (`0x02`)、设备私钥与动态 MQTT Token (`0x03`)。
- **现存缺陷**：
  - **零身份认证下发设备私钥**：在接收 `0x03` 子命令时，仅凭入参中的 13 位 `deviceSn` 字符串（通过 [`CertRequestDto.java:isValidSn`](file:///D:/ai_flow_space/hcp/hcp-breathe-netty/hcp-breathe-netty-api/src/main/java/com/kscloud/hcp/breathenetty/dto/CertRequestDto.java) 简单校验位数），无设备持有证明 (Proof-of-Possession) 与 mTLS 验证，直接从 Redis 提取设备私钥及 MQTT 动态密码回传客户端。
  - **私钥反向泄露风险**：服务端自行生成设备私钥并跨网下发，违背了“私钥不出设备安全芯片 (SE/TEE)”的基本公钥体系原则。

### 4. 离线 SD 卡上传解压通道（DF-22：`uploadSDCardData`）
- **实现位置**：[`MqBreatheSdFileRecordSmgConsumer.java:180-240`](file:///D:/ai_flow_space/hcp/hcp-breathe/hcp-breathe-biz/src/main/java/com/kscloud/hcp/breathe/consumer/MqBreatheSdFileRecordSmgConsumer.java#L180-L240)
- **通道机制**：消费端从 OSS 下载 `dayZip` 压缩包并在本地临时目录解压解析 EDF/TMP 文件。
- **现存缺陷**：
  - **Zip Slip 目录穿越**：在第 210 行直接调用 `ZipUtil.unzip(dayZipFile, workDir)`，未对 ZipEntry 文件名进行 `..` 相对路径校验与规范化校验。
  - **Zip Bomb 拒绝服务**：无解压体积上限保护、无压缩比配额限制，恶意构造的高压缩比文件可耗尽服务器磁盘与内存。

### 5. 设备全量数据永久清除控制面（DF-23：`delResetBreatheData`）
- **实现位置**：[`BreatheDeviceDataController.java:65-75`](file:///D:/ai_flow_space/hcp/hcp-breathe/hcp-breathe-biz/src/main/java/com/kscloud/hcp/breathe/controller/BreatheDeviceDataController.java#L65-L75) 与 [`BreatheDeviceDataServiceImpl.java:230-260`](file:///D:/ai_flow_space/hcp/hcp-breathe/hcp-breathe-biz/src/main/java/com/kscloud/hcp/breathe/service/impl/BreatheDeviceDataServiceImpl.java#L230-L260)
- **现存缺陷**：
  - **完全缺失权限与归属校验**：接口仅声明了 `@DeleteMapping("/delResetBreatheData/{deviceCode}")`，**无 `@PreAuthorize` 角色控制，无租户隔离（TenantId）校验，无调用者与设备所属关系核验**。
  - **不可逆物理清空**：直接调用各 Repository 物理删除指定设备在 MongoDB、MySQL 数据库中的全量秒级、分钟级、事件、结果及 OSS 归档记录，无延迟软删除缓冲期与双人审批。

---

## 三、 呼吸机上传链路 STRIDE 威胁矩阵

| 威胁 ID | STRIDE 分类 | 触发数据流与受影响组件 | 攻击行为与威胁场景 (Threat Action) | 影响资产 | 固有/残余风险 | 推荐整改措施 |
|:---:|:---:|:---:|---|:---:|:---:|---|
| **T-S-001** | **S (Spoofing)** | `DF-01` / `hcp-breathe-netty` | 伪造 13 位合法设备序列号，向 Netty 8089 发送伪造的实时治疗明文数据。 | 呼吸机治疗生理波形 (AST-02) | 25 → **20 (Critical)** | **M-003, M-008, M-013**<br>强制 mTLS 接入，设备独有私钥签名 |
| **T-S-002** | **T (Tampering)** | `DF-02` / `hcp-breathe-netty` | 提取全局常量 AES-CTR 密钥与 IV，构造、改写或重放 RSTDT 治疗结果包。 | 医疗诊断结论与病历 (AST-01, AST-02) | 25 → **20 (Critical)** | **M-002, M-013**<br>全面废止静态密钥，改用动态协商密钥与 HMAC |
| **T-S-003** | **S / I** | `DF-03` / `hcp-breathe-netty` | 仅凭枚举设备 SN 调用 CERT 命令，从 Netty 端口直接获取设备 TLS 私钥与 MQTT 动态 Token。 | 设备 PKI 私钥与接入凭证 (AST-03) | 20 → **20 (Critical)** | **M-008, M-009**<br>严禁云端下发私钥，推行本地密钥生成与 CSR 签发 |
| **T-S-020** | **T (Tampering)** | `DF-20` / `hcp-breathe` | 攻击者向 Kafka 队列直接注入或通过 Netty 注入伪造数据，消费者无签名校验直接持久化为患者真实病历。 | 患者电子病历档案 (AST-01) | 25 → **20 (Critical)** | **M-003, M-013, M-015**<br>入库前强制校验设备签名与防重放序列号 |
| **T-S-022** | **T / D** | `DF-22` / `hcp-breathe` | SD 卡上传压缩包利用 `ZipUtil.unzip` 实现 Zip Slip 覆盖服务器关键文件或 Zip Bomb 耗尽磁盘。 | 宿主机文件系统与可用性 (AST-07) | 25 → **20 (Critical)** | **M-012**<br>安全解压路径规范化校验（禁止 `..`），限制配额 50MB |
| **T-S-023** | **E / D** | `DF-23` / `hcp-breathe` | 普通认证用户越权调用 `/delResetBreatheData/{deviceCode}`，物理擦除指定呼吸机的全部历史数据。 | 设备全量历史数据 (AST-02, AST-07) | 25 → **20 (Critical)** | **M-004, M-011, M-016**<br>收归管理域、强校验租户/主体归属、实行软删除审批流 |
| **T-S-005** | **T (Tampering)** | `DF-05` / `hcp-breathe-netty` | 篡改 Redis 过期事件 key 伪造设备设置下发，扰乱工作模式。 | 设备配置参数 (AST-02) | 12 → **12 (Medium)** | **M-006, M-013, M-015**<br>引入 Redis ACL 与指令签名校验 |

---

## 四、 核心攻击链推演 (Top Abuse Paths)

### 场景 1：设备私钥与 MQTT 平台接入权限全网批量窃取
1. **构造探针**：攻击者根据康尚设备序列号规则（固定前缀 + 13 位编码，如 `Ma63424380025`）生成测试字典。
2. **连接边缘**：攻击者直接与公网开放的 Netty TCP 端口建立连接，发送十六进制 `COMMAND_CERT`，子命令传入 `0x03`（请求私钥与 MQTT Token）。
3. **窃取私钥**：[`BreatheCertCommandHandler.java:135`](file:///D:/ai_flow_space/hcp/hcp-breathe-netty/hcp-breathe-netty-biz/src/main/java/com/kscloud/hcp/breathenetty/handler/in/BreatheCertCommandHandler.java#L135) 验证 SN 长度合格后，直接将设备私钥与动态 Token 拼装回传。
4. **横向滥用**：攻击者取得真实设备的 mTLS 客户端私钥及 MQTT 身份，可以长期冒名接入 MQTT Broker，窃听控制指令或下发恶意固件。

### 场景 2：全局硬编码 AES 密钥与呼吸治疗病历投毒
1. **逆向获取密钥**：攻击者通过反编译客户端或通信模块固件，提取明文对称密钥 `1259632153695615` 与 IV。
2. **伪造 RSTDT 报文**：由于该协议使用 AES-CTR 流密码模式且未包含 HMAC，攻击者构造虚假的低血氧、严重呼吸暂停（AHI 飙升）体征数据并打包。
3. **投递与持久化**：发送至 Netty 8088 端口。服务端顺利解密并通过累加和校验后，将数据投递至 Kafka。
4. **医疗后果**：`hcp-breathe` 将毒化数据记入正式病历，导致医生误判患者病情加重并制定错误的用药或通气治疗方案。

### 场景 3：横向越权彻底清空任意医院科室治疗数据
1. **获取普通账号**：攻击者注册一个普通智护士 App 账号，取得合法的 JWT Bearer Token。
2. **识别目标设备**：通过其他越权接口（如设备列表或扫描医院呼吸机铭牌）取得目标设备的 `deviceCode`。
3. **发起删除请求**：调用 `DELETE /delResetBreatheData/Ma63424380025`。
4. **彻底销毁**：由于该接口缺乏租户归属与细粒度权限校验，微服务直接物理删除该设备关联的所有秒级波形、治疗统计及 OSS 归档，造成永久性的医疗数据灭失。

---

## 五、 针对性工程化缓解措施与落地指引 (M-001 ~ M-018)

| 措施编号 | 措施名称 | 针对缺陷与整改落地点 |
|:---:|---|---|
| **M-003** | **边缘接入强制 mTLS 加固** | 在 [`WifiBreathSocketChannelInitializer`](file:///D:/ai_flow_space/hcp/hcp-breathe-netty/hcp-breathe-netty-biz/src/main/java/com/kscloud/hcp/breathenetty/init/WifiBreathSocketChannelInitializer.java) 中挂载 Netty `SslHandler`，配置 TLS 1.3 双向证书认证（`ClientAuth.REQUIRE`），阻断公网明文 TCP 传输。 |
| **M-002** | **全局硬编码密钥彻底废止** | 彻底移除 [`AesUtil.java`](file:///D:/ai_flow_space/hcp/hcp-common/hcp-common-core/src/main/java/com/kscloud/hcp/common/core/util/AesUtil.java) 中的 `DEFAULT_KEY` 与 `VIPARA`。采用基于 TLS 动态协商会话密钥或基于 ECDH 的一次一密方案。 |
| **M-008** | **设备一机一密与硬件根凭证** | 废止“凭 13 位 SN 字符串即信任”的逻辑。设备必须内置安全芯片（SE/TPM），基于硬件私钥生成唯一数字身份。 |
| **M-009** | **禁止服务端下发私钥，推行 CSR 流程** | 重构 [`BreatheCertCommandHandler`](file:///D:/ai_flow_space/hcp/hcp-breathe-netty/hcp-breathe-netty-biz/src/main/java/com/kscloud/hcp/breathenetty/handler/in/BreatheCertCommandHandler.java)：设备在本地生成公私钥对，仅向云端提交证书签名请求 (CSR)，云端签发证书并回传；**严禁云端生成、下发或在 Redis 暂存设备私钥**。 |
| **M-013** | **体征数据完整性与防重放校验** | 在 `P/D/S/T/E` 与 `RSTDT` 报文中加入递增序列号、时间戳滑动窗口（5 分钟过期）与 HMAC-SHA256 签名，Kafka 消费者入库前校验签名真实性。 |
| **M-012** | **安全解压与文件路径规范化** | 重构 [`MqBreatheSdFileRecordSmgConsumer`](file:///D:/ai_flow_space/hcp/hcp-breathe/hcp-breathe-biz/src/main/java/com/kscloud/hcp/breathe/consumer/MqBreatheSdFileRecordSmgConsumer.java) 的解压逻辑：强制检查 `file.getCanonicalPath().startsWith(workDir.getCanonicalPath())`，禁止 `../` 相对路径；配置解压文件大小阈值（单包上限 50MB）。 |
| **M-004 / M-011** | **高危删除权限收敛与软删除审批** | 重构 [`BreatheDeviceDataController`](file:///D:/ai_flow_space/hcp/hcp-breathe/hcp-breathe-biz/src/main/java/com/kscloud/hcp/breathe/controller/BreatheDeviceDataController.java)：加入 `@PreAuthorize("@pms.hasPermission('breathe:device:reset')")`，校验调用者租户与设备绑定关系；将物理删除改造为逻辑软删除（保留 30 天回收期并支持双人复核审批）。 |
