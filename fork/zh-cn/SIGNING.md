# Peanuts Native 简体中文测试版：固定签名

本分支的 Actions 构建只上传用同一把专用密钥签名、且证书指纹已核对的 APK。应用名是
Peanuts Native，包名保持 `dev.nxnative.android.peanutszh`，不替代上游发行版。
如果 GitHub 没有配置密钥或指纹，构建会在安装依赖前停止，不会上传临时签名版本。

## 一次性设置

1. 在自己的电脑上用 JDK 的 `keytool` 创建此分支专用的 PKCS#12 密钥库。不要使用
   Android SDK 的默认调试密钥、上游发行密钥、密码样例或公开密钥。以下命令会
   提示输入自己的密码：

   ```sh
   keytool -genkeypair -keystore peanuts-zh-signing.p12 -storetype PKCS12 \
     -alias peanuts-zh -keyalg RSA -keysize 4096 -validity 10000 \
     -dname 'CN=Peanuts Native zh-CN'
   ```

2. 把 `peanuts-zh-signing.p12` 和密码安全备份在自己控制的地方，保持可以恢复。
   不要提交到 Git，不要放进聊天、Issue、Actions 缓存或制品。GitHub Secrets
   不能用来取回原文，不能代替备份。
3. 在仓库 **Settings → Secrets and variables → Actions** 配置：
   - Secret `PN_ZH_KEYSTORE_B64`：密钥库文件的 Base64 文本。
   - Secret `PN_ZH_KEYSTORE_PASSWORD`：同一密钥库密码。
   - Variable `PN_ZH_CERT_SHA256`：从密钥库导出的认证证书 SHA-256 十六进制指纹，
     64 个字符，不含空格或冒号。证书指纹是公开信息，不是密码。

   如已登录 GitHub CLI，macOS/Linux 也可在保存密钥库的目录中运行：

   ```sh
   base64 < peanuts-zh-signing.p12 | tr -d '\r\n' | \
     gh secret set PN_ZH_KEYSTORE_B64 --repo Fuck996/peanuts-native
   gh secret set PN_ZH_KEYSTORE_PASSWORD --repo Fuck996/peanuts-native
   # 上一条交互式输入密码，不要把实际密码写在命令参数里。
   # 这条仅输出公开证书的指纹。
   fingerprint="$(keytool -exportcert -storetype PKCS12 \
     -keystore peanuts-zh-signing.p12 -alias peanuts-zh | shasum -a 256 | cut -d ' ' -f 1)"
   gh variable set PN_ZH_CERT_SHA256 --repo Fuck996/peanuts-native --body "$fingerprint"
   ```

在本分支的 Actions 运行页点 **Re-run failed jobs**；新任务在排队时读取仓库
Secrets。Gradle 以及下载依赖的步骤不接收密钥。签名步骤在临时目录中解码，
结束（包括异常退出）后删除密钥副本。只在 APK 的证书与指纹相同后上传 APK。

签名工作流和能修改其受信分支的账号都要由仓库所有者控制。只合并已审核的代码，
不要给陌生的 Pull Request 暴露此工作流的签名秘密。不要在版本更新时替换密钥或指纹。

## 实机覆盖升级验收

需要实机验收的适配和修复先把源码提交到现有签名分支，由 GitHub Actions 构建并使用固定证书签名，再用 Actions 制品执行覆盖升级。只有用户明确要求隔离测试时，才使用并排测试包。公开 Release 或更新渠道须另行授权。

实机验收统一使用正式包名 `dev.nxnative.android.peanutszh` 和仓库固定的发布签名。使用签名流水线生成的待发布 APK，在保留已装正式版和全部应用数据的情况下，直接覆盖安装到同一设备、同一 Android 用户。无需为实机验收另装并排测试包。

1. 安装前记录设备上的版本、versionCode、应用 UID 和签名证书 SHA-256。核对待安装 APK 的包名及证书指纹，新版本的 versionCode 须高于已装版本。
2. 使用 `adb install -r <APK>` 覆盖升级。遇到包名、签名或版本不匹配时，暂停安装并核对产物，保留设备现有安装和数据。
3. 首次启动后核对版本、应用 UID 和现有数据是否保留，然后直接测试本次新增或修改的游戏。只有改动涉及原有游戏的启动、渲染、存档或伴侣路径时，才选受影响的原有游戏做回归。若升级触发着色器准备，记录准备结果和游戏实测结果。

## 安装和更新

以前 Actions 自动生成的 0.1.6 / 0.1.7 测试密钥无法从 APK 恢复，因此第一个固定签名
版本不能覆盖那些旧测试版。请自己先备份存档、游戏包与设置，再卸载旧测试版并装入新的
固定签名 APK。之后保持应用包名、签名证书不变，同版本修正和新版可覆盖安装。
中文分支在 `fork/zh-cn/VERSION` 中保留主分支三段版本，第四段为 4NPC Mod 修订号。Android 沿用四段版本码公式
`versionCode = 主版本 × 10000000 + 次版本 × 100000 + 补丁版本 × 100 + 修订版本`。
首个在线更新引导版 0.1.11.1 的版本码高于之前的 1012。后续版本必须递增。
正式发行附件使用 `Peanuts-Native-<版本>-zh-CN.apk`，并与 Release 标签中的版本一致。
[应用更新发布说明](UPDATES.md)
