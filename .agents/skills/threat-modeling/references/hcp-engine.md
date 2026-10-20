# HCP 历史建模引擎参考（仅适用于明确获准的 HCP 范围）

以下保留原项目方法与示例，不是当前部署/版本/CLI 可用性证明，不适用于 UI、Android 或其他项目。不得为满足此参考自动跨仓读取 HCP、安装 Node/Ajv、生成文件或执行命令。实际环境与输出范围须另核对；源码工作区前缀与独立 HCP 根路径不同，不能盲目复制命令。

# Enterprise Threat Modeling & Threat Dragon Tooling Skill

This skill standardizes the end-to-end security threat modeling workflow, STRIDE analysis, and OWASP Threat Dragon (`Threat-Dragon-ng v2.6.x`) model lifecycle management.

---

## 1. Core Principles

1. **Evidence-Based Modeling**:
   - Every identified threat, entry point, and data flow must be grounded in actual source code (e.g. annotations `@Inner(false)`, filter configurations, crypto utilities, and database operations).
   - Differentiate strictly between confirmed code vulnerabilities and architectural boundary risks.

2. **Clean Layered Topology (Anti-Spider-Web Layout)**:
   - Always organize diagrams into clear architectural tiers from left to right:
     - `Col 0`: External Actors & Clients (Actors)
     - `Col 1`: Ingress Gateways & Protocol Handlers (Gateways/Netty)
     - `Col 2`: Message Bus & API Aggregation/BFF (BFF & Pipelines)
     - `Col 3`: Core Domain Microservices (Domain Services)
     - `Col 4`: Persistent Storage & Database Clusters (Databases)
     - `Col 5`: External Cloud Integrations & Egress Boundaries (External Cloud)
   - Never allow long-distance lines to cross through intermediate components. Use dedicated horizontal corridor waypoints (`vertices`) or adjacent column routing.

3. **STRIDE-per-Element Compliance**:
   - Flows: `T` (Tampering), `I` (Information disclosure), `D` (Denial of service).
   - Stores: `T`, `R` (Repudiation), `I`, `D`.
   - Actors: `S` (Spoofing), `R`.
   - Processes: All STRIDE categories (`S`, `T`, `R`, `I`, `D`, `E`).

4. **Zero-Destruction Bidirectional Maintenance**:
   - Never overwrite manual GUI adjustments (dragged positions, custom annotations, 'Mitigated' statuses).
   - Use the built-in `merge` command to reconcile code-derived models with GUI-modified models.

---

## 2. CLI Tooling Reference

The enterprise engine is located at `hcp/tools/threat_dragon_engine/`.

### 2.1 Full Compilation & Health Check Pipeline
```bash
# Execute from workspace root:
python -m hcp.tools.threat_dragon_engine.cli all --project hcp \
  --model-out hcp/docs/security/threat-model/threat-model.json \
  --model-sync D:/ai-workflow-lab/artifacts/evidence/threat-modeling/threat-model-full.json \
  --report-out hcp/docs/security/threat-model/risk-register.md \
  --schema hcp/docs/security/threat-model/threat-dragon-v2.schema.json

# Or execute inside subproject hcp/:
cd hcp && python -m tools.threat_dragon_engine.cli all --project hcp
```

### 2.2 Rebuild Threat Model JSON
```bash
python -m hcp.tools.threat_dragon_engine.cli build \
  --project hcp \
  --out hcp/docs/security/threat-model/threat-model.json \
  --sync-to D:/ai-workflow-lab/artifacts/evidence/threat-modeling/threat-model-full.json
```

### 2.3 Health & Schema Validation (CI/CD Quality Gate)
```bash
python -m hcp.tools.threat_dragon_engine.cli check \
  --model hcp/docs/security/threat-model/threat-model.json \
  --schema hcp/docs/security/threat-model/threat-dragon-v2.schema.json
```
Checks:
- `0` dangling flow endpoints (source/target cell existence).
- `0` dangling ports.
- `0` orphaned threats.
- String-based scores (`score: "20"`).
- Official OWASP Threat Dragon v2.6.x JSON Schema compliance via Ajv.

### 2.4 Update Markdown Risk Register
```bash
python -m tools.threat_dragon_engine.cli report \
  --project hcp \
  --out docs/security/threat-model/risk-register.md \
  --sync-to hcp/docs/security/threat-model/risk-register.md
```

### 2.5 Reconcile Manual GUI Edits (Merge)
```bash
python -m tools.threat_dragon_engine.cli merge \
  --base-model docs/security/threat-model/threat-model.json \
  --gui-model path/to/threat-model-edited-in-gui.json \
  --out docs/security/threat-model/threat-model.json
```

---

## 3. Threat Dragon GUI Best Practices

1. **Viewing Order**:
   - **Architecture Overview**: Open `D0 平台总览`. Zoom out using mouse wheel to **40%～60%** for full panoramic view of the 6 tiers.
   - **Service Deep-Dive**: Switch to sub-diagrams `D1` through `D6`. Each diagram focuses on a single microservice domain (9～19 nodes) with zero line crossings.
2. **Inspecting Threats**:
   - Elements highlighted with **Red borders** (`stroke: #D32F2F`) contain Open threats.
   - Click on the node or edge to open the Threat Dragon right drawer and inspect STRIDE findings, severities, and M-001~M-018 mitigations.
3. **Editing & Saving**:
   - You can reposition nodes, add new threat descriptions, or change status to `Mitigated`.
   - After saving, run `merge` command to sync changes back into version control.
