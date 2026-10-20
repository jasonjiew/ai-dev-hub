# WEB 与 Vue 检查参考

先读 package.json、锁文件、项目规则及实际组件。通用 WEB 项按契约检查；仅在实际使用 Vue 时应用 Vue 专属项，不给其他框架套 Composition API。

- 请求参数、响应码、错误展示、分页/筛选和取消语义一致；前端隐藏按钮不是服务端授权，敏感数据不能放 URL 或完整日志。
- 异步响应可能晚到时核对重复提交、旧请求覆盖、页面关闭/卸载后回写，以及失败后 loading/输入恢复。
- Vue 检查 props 修改、响应性丢失、computed 副作用、watch 重复请求/互相同步、定时器/订阅清理及实际缓存失效。
- 一份状态有明确归属；不要镜像存储、重复封装请求层，或仅按文件大小强拆组件/composable。
- TypeScript 类型、后端 ID 精度、日期时区/格式及空值处理遵守真实接口，不用默认空数组/成功状态掩盖失败。
- 只有锁定版本支持时才讨论 defineModel、响应式 props 解构、onWatcherCleanup 等新 API；不因上游示例要求升级。
- 测试沿用项目现有机制；没有 Vitest/Playwright/vue-tsc 时不编造已运行结果，不为审查自动安装。

不把框架偏好或新写法当必改缺陷；用真实用户操作、请求顺序与错误后果支持发现。

Vue 方法参考 awesome-skills/code-review-skill 的 vue.md（MIT），仅保留适用版本及行为风险项；来源与许可见 [来源](../SOURCE.md) 和 [新增来源许可](../THIRD_PARTY_LICENSES.md)。
