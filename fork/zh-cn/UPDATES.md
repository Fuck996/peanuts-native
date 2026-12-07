# 花生中文分支应用更新

花生中文分支在启动时自动检查 `Fuck996/peanuts-native` 的 APK 更新。
「设置 → 应用 → 检查更新」也使用同一个源。安装会显示 Android 的确认窗口。
APK 需保持 `dev.nxnative.android.peanutszh` 包名与现有固定签名。

## 版本规则

显示版本使用主分支的三段基线版本，加上作者和 Mod 修订号，例如
`0.1.11 · 4NPC Mod r2`。引导版 `0.1.11.1` 是同一基线的 r1。
同一基线每公开发布一次，修订号递增。同步到新的三段主分支版本后从 r1 开始。
同步同一基线内的上游热修时继续递增当前 Mod 修订号。

安装和更新沿用花生可比较的数字格式，其前三段来自 `peanuts/VERSION`，
第四段为 Mod 修订号。对应关系如下。

| 位置 | 示例 |
| --- | --- |
| 关于页和 Release 标题 | `0.1.11 · 4NPC Mod r2` |
| `fork/zh-cn/VERSION` 和 Android versionName | `0.1.11.2` |
| GitHub Release 标签 | `v0.1.11.2` |
| APK 附件 | `Peanuts-Native-0.1.11.2-zh-CN.apk` |

发布时将经过现有签名和验证步骤的 APK 放到本仓库正式 Release。
GitHub API 必须返回该附件的 SHA-256 和文件大小，版本号和 versionCode 都须高于上一版。
