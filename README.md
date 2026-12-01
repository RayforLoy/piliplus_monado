# PiliPlus Monado · HUAWEI CV10

Android arm64 播放器。CV10 外屏未就绪时，PiliPlus 直接打开手机竖屏界面，可以登录、搜索、浏览和播放视频。接好头显并识别到外屏后，当前页面切换到头显内的 OpenXR 面板。浏览时拔下头显会回到手机上的同一页面。头显内选片后默认进入影院，退出影院回到浏览页。手机屏幕显示状态，可继续使用 Monado 的手机手柄控制条。

## 安装包

发布包均为 ARM64（`arm64-v8a`），使用相同包名和签名。在发布页下载对应 APK，并用 `SHA256SUMS.txt` 校验。 [GitHub Releases](https://github.com/RayforLoy/piliplus_monado/releases)

| 手机系统 | 安装包 | 内存页 |
| --- | --- | --- |
| Android 10–14（API 29 起） | `PiliPlus-CV10-rc6-arm64-android10-14.apk` | 4 KiB |
| Android 15 及以上（API 35 起） | `PiliPlus-CV10-rc6-arm64-android15-plus.apk` | 4 KiB、16 KiB |

Android 14 的 4 KiB 模拟器和 Android 15 的 16 KiB 模拟器分别通过对应 APK 的竖屏启动及 OpenXR 库加载。Android 11 模拟器能够安装兼容包，其 ARM 翻译器在启动上一版和新版的 Flutter 时均触发非法指令。Android 10/11 的 ARM 真机及本发布包的 CV10 镜片画面待验证。

连接 CV10 后由 Broker 选中的 Monado CV10 提供 OpenXR 运行时。眼镜端使用体验取决于手机的 DisplayPort 输出、USB 主机模式和运行时版本。 [Fold7 与 Monado CV10 rc.9 手册](https://github.com/RayforLoy/HUAWEI_CV10_EVO/blob/3dafcf6/docs/fold7-rc9-handoff-20261129.md)

## 头显内操作

同时使用手机手柄和 CF20 时，选片页与影院会分别显示运行时提供的左右手模型。按任一只手的确认键会将蓝色光束和点击交给这只手，按住拖动期间保持该手控制。松开后光束留在上次操作的手上，首次使用优先右手。单只手柄也可独立操控。

连接 CF20 后，如果运行时提供 `XR_EXT_render_model` 和 `XR_EXT_interaction_render_model`，选片页和影院会显示运行时提供的手柄模型。按键朝上正常握持，蓝色光束沿 OpenXR 瞄准方向延伸到本帧命中的界面，光点叠在末端。指向空处时光束长 1.25 米，瞄准跟踪中断时光束消失。手机操控和缺少模型扩展的旧 Monado 也可显示光束。长按 CF20 的 Home 键使用 Monado 的回正功能。APK 从运行时读取模型和贴图。

在 OpenXR Broker 选择支持手机手柄与 CF20 的 **Monado CV10**。使用手机时先在 Monado 启用「手机操控 OpenXR 应用」，再打开 PiliPlus。手机或 CF20 均可瞄准并按确认。浏览面板下方有返回、上下翻页、键盘、回正和退出。CF20 可按住确认拖动，手机可用上下翻页按钮。头显键盘支持英文字母、数字与常用符号，可输入 BV 号和英文搜索词。

影院内按确认显示播放控制。用指针操作播放、进度、字幕、弹幕和设置，点播放器左侧退出按钮返回浏览。巨幕影院的齿轮菜单中，「画面设置」可调节画面尺寸和观看距离。点击每行中间的数值可复位，两项设定各自保存。关闭旧版「自动 VR」开关时，视频仍可在头显里的详情面板播放，点页面上的 VR 按钮可进入影院。

点影院齿轮打开包含「视频分辨率」「分辨率限制」的设置面板。面板位于画面中央，宽和高都是 Fold7 原先安装的双手柄缩放版的 200%，横向视角从约 23° 增至 45°，使用 2048 × 880 纹理。点击面板顶部的「查看深度图」即可在影院画面上查看实时相对深度，红色较近，蓝色较远。普通巨幕使用内置深度估算，AI 合成 3D 使用当前配置的深度来源。暂停时也能查看当前帧。再次打开齿轮菜单并点击「返回原画」即可退出预览。

在影院设置顶部点「防抖跟随」，或在选片工具栏点「跟随」，即可用同一个开关控制选片页、巨幕画面和设置面板。默认关闭，开关状态会保存。头部朝向与画面相差约 4° 时，画面开始平滑对齐。向肩侧歪头时，画面也会绕视野中心旋转，工具栏、字幕和弹幕会一起转动。按住确认键或拖动画面时暂停跟随，松手约 300 毫秒后继续。关闭时画面停在当前姿态。播放 VR180/360 时，跟随作用于操作面板。

搭配 **Monado CV10 v0.1.4-rc.4**，轻点手机触摸板并抬手即可确认。滑动或持续按住只提供触点。手机与 CF20 配对使用时，请用影院齿轮里的「画面设置」调整尺寸或观看距离；CF20 仍可按住确认拖动。

使用两只都能持续发送 OpenXR 确认按下状态的控制器时，巨幕影院还支持双手缩放。两手同时按住确认，拉开放大、合拢缩小，松开任一键保存。3DoF 控制器依赖估算的握持间距，可在拉合时略微向外或向内转动手腕。两手在线时，影院的单次点击在松手时生效。

手机在浏览和影院均请求竖屏。头显内的首页、搜索和详情使用独立的 640 × 480 dp Flutter 视口，按 4:3 横屏排版。影院由 media_kit/mpv 播放，按片源画幅显示。手机和 CF20 通过 `/interaction_profiles/khr/simple_controller` 的左右手瞄准和确认绑定控制。浏览工具栏和键盘位于面板下方，确认键的轻微抖动按点击处理，位移超过 14 dp（或更大的系统触摸阈值）才开始拖动。

巨幕影院的普通弹幕在视频上方，文本字幕在视频下方。两块面板都与视频留间距并在不同深度提交给双眼。VR180/360 和原有「3D 环绕」弹幕仍使用各自的环绕布局。片源内嵌画面的硬字幕随视频显示。

冷修版在浏览会话启动时请求 90 Hz。实际呈现频率由 OpenXR 运行时和系统显示链决定。播放器只在确认 mpv 的视频输出目标被切走时重新绑定 Surface，缓冲期间维持当前目标。冷启动拖影、偶发破音、双眼文本位置和手柄手感待 Fold7 实机复测。

Monado 影院从首个视频帧直接开始播放。PiliPlus 采用默认音频设置时，影院依次尝试 AudioTrack、AAudio、OpenSL ES，退出时恢复原来的输出顺序。用户自选的后端用其现有顺序。`PiliVR` 日志记录 mpv 实际使用的输出后端、采样率和样本格式。

## 源码与构建

第一个提交保留 Quest3 11.19 分发包 Source 目录的原始内容（签名私钥除外）。归档 SHA-256 为 `0f6de4efe4e19c4c1097e6019c639e4e4a046aa4cbd946813d1dc2781c492388`。第二个提交包含 CV10 的原生渲染修改、OpenXR 发现声明和构建入口。上游说明见 [README.upstream.md](README.upstream.md)。

在 Windows 安装 Python 3.11+、JDK 17+、Android SDK Platform 37、Build Tools 36.0.0 和 NDK r28c（28.2.13676358）。将 `ANDROID_HOME` 指向 SDK。如果 NDK 装在 SDK 默认目录之外，通过 `ANDROID_NDK_HOME` 指定。默认使用本机的 `.android/debug.keystore`。设置 `CV10_ANDROID_KEYSTORE` 可使用已有的更新签名。

```powershell
python build.py --android-profile android10 --output dist/PiliPlus-CV10-rc6-arm64-android10-14.apk
python build.py --android-profile android15 --output dist/PiliPlus-CV10-rc6-arm64-android15-plus.apk
```

脚本按所选 API 编译原生库和 `java/` 下的 VR 类，使用 `apktool/` 中的 Flutter 引擎、Dart 产物和 Activity 接线。Android 15 包使用 16 KiB 对齐的 OpenXR Loader 1.1.65 和 NDK r28c C++ 运行库。脚本检查每个 ARM64 库的 ELF 对齐，并完成 APK 对齐和签名验证。覆盖安装需要与已安装 APK 使用相同签名。 [OpenXR Loader 来源](deps/openxr_loader_16k/README.md)

## 本地构建与验证

2026-11-28 的 4:3 与 CF20 整合调试包为 `dist/PiliPlus-CF20-ray-AA.apk`（arm64-v8a，48,191,882 字节），APK 签名方案 v2/v3 与 16 KB ZIP 对齐校验通过。Fold7 实测手机主屏为 1080 × 2520，浏览会话将 1680 × 1260 的 Flutter 画面送入 OpenXR。佩戴者确认选片页的射线锯齿改善，影院中的射线显示正常。

SHA-256 `4fff209763a5ff7b9039d1b452e7a3de7906c163f57a371c7e803f20c5b6343a`

影院尺寸与音频冷修包为 `dist/PiliPlus-CV10-cinema-audio.apk`（arm64-v8a，48,195,978 字节），签名 v2/v3、16 KB ZIP 对齐和六个画面按钮的点击逻辑校验通过。旧包实机日志记录了 OpenSL ES 输出与开场幕布触发的音轨暂停和恢复。新包的 USB 音频长播效果待 Fold7 复测。

SHA-256 `6da4273ea679d5f23ccd9fdface17c1b543220e8e16b75dec05b0169beac39e9`

双手柄缩放包为 `PiliPlus-CV10-dual-controller-zoom.apk`（arm64-v8a，48,195,978 字节），以 `cv10-dual-controllers-20261128` 为基线，配套 Monado CV10 v0.1.4-rc.3。签名 v2/v3 与 16 KB ZIP 对齐通过。输入回放覆盖先后按下、双手放大与缩小、追踪中断和松手保存。新手势待 Fold7 佩戴复测。

SHA-256 `261c09080f5007203e8300c21fd0c154158ef2a29a8954bae26e32352114bac2`

影院设置与深度预览包为 `PiliPlus-CV10-cinema-settings-depth.apk`（arm64-v8a，48,200,074 字节），基于播放器 `f762b45` 构建。主机测试覆盖放大后的射线命中、菜单操作、暂停帧深度生成及着色器链接。APK 签名 v2/v3 和 16 KB ZIP 对齐通过，待 CV10 镜片复测。

SHA-256 `7018551cb84a18dbc47798e813da85003c1fa024aac3006629b48fdd0bb7e1b0`

200% 设置与防抖跟随包为 `PiliPlus-CV10-settings-200-head-follow.apk`（arm64-v8a，48,200,074 字节），播放器基线为 `2a0ea08`，配套运行时为 Monado CV10 v0.1.4-rc.9。主机测试覆盖分辨率与限制档位、深度图、跟随及关闭按钮的命中，另覆盖转头、抖动、输入暂停与追踪中断。签名 v2/v3 与 16 KB ZIP 对齐通过，佩戴效果待实机验收。

SHA-256 `f7866278fa396708eb85902d5f4e1ff100625eb8455fe601c4cfe0417985436e`

支持手机模式的安装包为 `PiliPlus-CV10-phone-mode.apk`（arm64-v8a，48,200,074 字节），基于 `0f944df`。Android 16 模拟器验证了无头显冷启动、登录表单与系统键盘、返回搜索结果和打开视频详情。普通外屏接入时维持手机界面，模拟 CV10 外屏上的 OpenXR 初始化失败会恢复原搜索页面。签名与上一版一致。Fold7 实机插拔和镜片画面待验证。

SHA-256 `105536c9da2229d8f08f2162cfde0b30c7def997d20199c0f8f109ae4bbe2cbe`

跟随旋转修复包为 `PiliPlus-CV10-head-roll.apk`（arm64-v8a，48,200,074 字节），基于手机模式版 `e987e1e`。主机姿态回放覆盖单独侧倾、多轴转动、跨越 ±180°、按键暂停与追踪中断。旋转后的设置、工具栏、平面及曲面画布命中通过校验。APK 签名和 16 KiB ZIP 对齐验证通过。CV10 镜片效果待 Fold7 复测。

SHA-256 `06667891768d343152a159f2649c55d9c987648554aef7edbe5050df54b6519c`
