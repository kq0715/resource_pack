# OC Action Pack Zip Builder

这是一个 ComfyUI 自定义节点仓库。

安装方式：

- 直接把这个仓库 clone 到 ComfyUI 的 `custom_nodes/resource_pack` 目录下
- 或者把仓库内容复制到任意一个 `custom_nodes/<your_node_dir>` 目录下

重启 ComfyUI 后即可加载。

节点名：

- `OC Action Pack Zip Builder`

支持两种模式：

- `single_right90`
- `eight_directions_show_breathe`

其中：

- `single_right90` 需要 `walk_right_90` 的 4 张帧图
- `eight_directions_show_breathe` 需要 8 个 walk 方向 + `show` + `breathe`

动作键和帧数要求如下：

- `walk_front`: 4
- `walk_back`: 4
- `walk_left_45`: 4
- `walk_left_90`: 4
- `walk_left_135`: 4
- `walk_right_45`: 4
- `walk_right_90`: 4
- `walk_right_135`: 4
- `breathe`: 4
- `show`: 12

## 输入方式

优先使用：

- `resource_links_json`

格式示例：

```json
{
  "walk_right_90": [
    "https://example.com/walk_right_90_1.webp",
    "https://example.com/walk_right_90_2.webp",
    "https://example.com/walk_right_90_3.webp",
    "https://example.com/walk_right_90_4.webp"
  ]
}
```

完整模式示例：

```json
{
  "walk_front": ["https://example.com/walk_front_1.webp", "https://example.com/walk_front_2.webp", "https://example.com/walk_front_3.webp", "https://example.com/walk_front_4.webp"],
  "walk_back": ["https://example.com/walk_back_1.webp", "https://example.com/walk_back_2.webp", "https://example.com/walk_back_3.webp", "https://example.com/walk_back_4.webp"],
  "walk_left_45": ["https://example.com/walk_left_45_1.webp", "https://example.com/walk_left_45_2.webp", "https://example.com/walk_left_45_3.webp", "https://example.com/walk_left_45_4.webp"],
  "walk_left_90": ["https://example.com/walk_left_90_1.webp", "https://example.com/walk_left_90_2.webp", "https://example.com/walk_left_90_3.webp", "https://example.com/walk_left_90_4.webp"],
  "walk_left_135": ["https://example.com/walk_left_135_1.webp", "https://example.com/walk_left_135_2.webp", "https://example.com/walk_left_135_3.webp", "https://example.com/walk_left_135_4.webp"],
  "walk_right_45": ["https://example.com/walk_right_45_1.webp", "https://example.com/walk_right_45_2.webp", "https://example.com/walk_right_45_3.webp", "https://example.com/walk_right_45_4.webp"],
  "walk_right_90": ["https://example.com/walk_right_90_1.webp", "https://example.com/walk_right_90_2.webp", "https://example.com/walk_right_90_3.webp", "https://example.com/walk_right_90_4.webp"],
  "walk_right_135": ["https://example.com/walk_right_135_1.webp", "https://example.com/walk_right_135_2.webp", "https://example.com/walk_right_135_3.webp", "https://example.com/walk_right_135_4.webp"],
  "breathe": ["https://example.com/breathe_1.webp", "https://example.com/breathe_2.webp", "https://example.com/breathe_3.webp", "https://example.com/breathe_4.webp"],
  "show": ["https://example.com/show_1.webp", "https://example.com/show_2.webp", "https://example.com/show_3.webp", "https://example.com/show_4.webp", "https://example.com/show_5.webp", "https://example.com/show_6.webp", "https://example.com/show_7.webp", "https://example.com/show_8.webp", "https://example.com/show_9.webp", "https://example.com/show_10.webp", "https://example.com/show_11.webp", "https://example.com/show_12.webp"]
}
```

如果不想传 JSON，也可以分别填写：

- `walk_right_90_links`
- `walk_front_links`
- `walk_back_links`
- `walk_left_45_links`
- `walk_left_90_links`
- `walk_left_135_links`
- `walk_right_45_links`
- `walk_right_135_links`
- `breathe_links`
- `show_links`

每个字段支持：

- 多行 URL
- 多行本地文件路径
- JSON 数组字符串

仓库里也放了两个模板文件：

- `examples/single_right90.links.template.json`
- `examples/eight_directions_show_breathe.links.template.json`

## 输出命名

节点会按资源包规范重命名输出文件：

- `single_right90` 输出：
  - `walk_right_90_00001_.webp`
  - `walk_right_90_00002_.webp`
  - `walk_right_90_00003_.webp`
  - `walk_right_90_00004_.webp`
- `eight_directions_show_breathe` 输出：
  - 8 个方向 walk 各 4 帧
  - `breathe_00001_` 到 `breathe_00004_`
  - `show_00001_` 到 `show_00012_`

## 输出

节点会在 ComfyUI `output/oc_action_packs/` 下生成：

- 一个解包目录
- 一个 zip 文件

zip 内包含：

- `config.json`
- `frame_intervals.json`
- `manifest.json`
- 所有按规范重命名后的 `.webp`

## 测试结果

已经用本地样例包回归通过：

- 8 方向完整包：`51` 个文件
- 单 `right90` 包：`7` 个文件

测试产物在：

- `/Users/xiekaiqi/Temp/comfyui_test/output/oc_action_packs/test_full_pack.zip`
- `/Users/xiekaiqi/Temp/comfyui_test/output/oc_action_packs/test_single_right90.zip`
