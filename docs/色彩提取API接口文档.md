# 色彩提取工作流 API 调用文档

## 概述

本文档定义了色彩提取节点工作流与UI界面对接的API接口规范。

---

## 1. 核心接口：色彩提取

### 接口信息
- **接口名称**: 色彩提取
- **请求方法**: POST
- **Content-Type**: application/json
- **功能描述**: 从上传的图片中提取指定数量的主体颜色

### 请求参数

| 参数名 | 类型 | 必填 | 说明 | 示例值 |
|--------|------|------|------|--------|
| color_reference_image | Object | 是 | 图片文件对象 | 见下方说明 |
| └─ url | String | 是 | 图片URL地址（支持http/https） | "https://example.com/image.jpg" |
| └─ file_type | String | 否 | 文件类型（image/video/audio/document/default） | "image" |
| n_colors | Integer | 否 | 提取颜色数量，默认4，范围2-10 | 4 |

### 请求示例

```json
{
  "color_reference_image": {
    "url": "https://example.com/image.jpg",
    "file_type": "image"
  },
  "n_colors": 8
}
```

### 响应参数

| 参数名 | 类型 | 说明 |
|--------|------|------|
| dominant_colors | Array[Object] | 主导色列表，按占比降序排列 |
| └─ hex | String | 十六进制色号，如"#FF9E2F" |
| └─ name | String | 中国传统色名称，如"明黄" |
| └─ percentage | Float | 占比百分比，如32.5 |
| └─ rgb | Array[Integer] | RGB值，如[255, 158, 47] |
| color_palette | String | 色彩描述文本 |
| color_prompt_segment | String | 用于提示词的色彩片段 |
| color_mood | String | 智能色彩氛围描述 |
| color_extraction_performed | Boolean | 是否成功执行色彩提取 |

### 响应示例

```json
{
  "dominant_colors": [
    {
      "hex": "#FFA238",
      "name": "明黄",
      "percentage": 37.7,
      "rgb": [255, 162, 56]
    }
  ],
  "color_palette": "明黄(#FFA238，占37.7%)、杏黄(#F2B65C，占29.1%)...",
  "color_prompt_segment": "明黄(#FFA238，占37.7%)、杏黄(#F2B65C，占29.1%)...",
  "color_mood": "明亮温暖",
  "color_extraction_performed": true
}
```

### 错误响应示例

```json
{
  "error": "图片URL无效或无法访问",
  "color_extraction_performed": false
}
```

---

## 2. 前端UI对接说明

### 2.1 图片上传处理

用户点击或拖拽图片到上传区域，前端将图片转换为可访问的URL，将URL作为 `color_reference_image.url` 传递给API。

### 2.2 颜色数量选择器

输入框限制：`min="2" max="10" value="4"`，将用户输入的值作为 `n_colors` 参数传递。

### 2.3 结果渲染

- 饼图：Canvas绘制扇形图展示各颜色占比
- 图例：颜色名称+色块+百分比
- 颜色卡片：色块预览+十六进制+传统色名+RGB+占比

---

## 3. 注意事项

### 3.1 图片URL要求
- 必须是可公开访问的URL
- 支持的格式：JPG, PNG, WEBP
- 建议图片大小：小于5MB

### 3.2 错误处理
- 图片无法访问：返回 `color_extraction_performed: false`
- 参数验证失败：返回HTTP 400错误
- 服务端错误：返回HTTP 500错误

### 3.3 性能优化
- 图片会自动缩放到最大300px进行颜色提取
- 建议前端对图片进行压缩后再上传
- 历史记录建议限制最多保存50条
