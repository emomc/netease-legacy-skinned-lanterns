# Legacy Skinned Lanterns

这是 `Steven-Baez/legacy-skinned-lanterns` 的基岩版附加包移植。资源端保留了上游灯笼元素和 UV，行为端提供 54 种外观的普通/灵魂变体，共 108 个方块。

## 内容

- 108 个可放置、可破坏并会掉落自身的灯笼方块
- 普通灯笼亮度 15，灵魂灯笼亮度 7
- 上游的 102 个配方，以及水母和小土豆灯笼的 6 个补充配方
- 中英文名称、本地化和资源包图标

## 重新生成

开发源码和生成器存放在组件目录之外，避免被网易打包器识别为无关文件。`.src` 是上游源码的解压目录。安装 Pillow 后，在开发目录运行：

```powershell
& "C:\Users\Administrator\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" tools\port_legacy_skinned_lanterns.py3 --workspace "..\..\AddOn\53242770a5b84a51a38a8493d7fb7276"
```

脚本会重新生成 `behavior_pack_dtkJIRvi` 和 `resource_pack_yrSEwfWe`，并保留 `emomcgddl` 命名空间以避免和其他附加包冲突。
