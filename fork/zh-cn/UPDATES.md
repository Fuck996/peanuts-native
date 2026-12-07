# 花生中文分支应用更新

花生中文分支在启动时自动检查 `Fuck996/peanuts-native` 的 APK 更新。
「设置 → 应用 → 检查更新」也使用同一个源。安装会显示 Android 的确认窗口。
APK 需保持 `dev.nxnative.android.peanutszh` 包名与现有固定签名。

发布时将经过现有签名和验证步骤的 APK 放到本仓库正式 Release。
例如 `v0.1.11.1` 标签下的文件是 `Peanuts-Native-0.1.11.1-zh-CN.apk`。
GitHub API 必须返回该附件的 SHA-256 和文件大小，版本号和 versionCode 都须高于上一版。
