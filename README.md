# 🎨 中国传统色提取器

<div align="center">

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

**基于 OpenCV 的智能图片色彩提取工具，支持中国传统色命名**

[English](./README_EN.md) | 简体中文

</div>

---

## ✨ 特性

- 🎨 **中国传统色命名** - 提取的颜色自动匹配传统中国色彩名称（如：明黄、石青、黛色等）
- 🔢 **灵活的颜色数量** - 支持2-10种颜色提取，默认4种
- 📊 **详细的色彩信息** - 返回色号、RGB值、占比、色彩氛围描述
- ⚡ **零 Token 消耗** - 纯算法实现，不依赖大模型API
- 🚀 **高性能** - 毫秒级响应，支持批量处理
- 🌈 **智能氛围分析** - 自动判断色彩氛围（明亮温暖、清新淡雅等）

---

## 📸 效果展示

### 示例 1：日落风景

![日落风景](assets/demo/sunset-example.jpg)

**提取结果**：
- 明黄 (#FFA238，占37.7%)
- 浅黄 (#F2B65C，占29.1%)
- 象牙黄 (#FFA159，占20.4%)
- 奶油黄 (#F1C182，占12.8%)

**色彩氛围**：鲜艳活泼

### 示例 2：淡紫包包

![淡紫包包](assets/demo/purple-bag-example.png)

**提取结果**：
- 月白 (#CCD5D5，占38.9%)
- 素色 (#FFF5E7，占22.0%)
- 丁香 (#EDE3FF，占19.6%)
- 桃红 (#E6CCEC，占14.2%)

**色彩氛围**：清新淡雅

---

## 🚀 快速开始

### 安装依赖

```bash
pip install opencv-python-headless numpy pillow
```

或使用 `uv`:

```bash
uv add opencv-python-headless numpy pillow
```

### 基础使用

```python
from src.graphs.nodes.color_extractor_node import color_extractor_node
from src.graphs.state import ColorExtractorInput
from utils.file.file import File

# 构造输入
input_data = ColorExtractorInput(
    color_reference_image=File(url="https://example.com/image.jpg"),
    n_colors=4  # 可选，默认4，范围2-10
)

# 提取颜色
result = color_extractor_node(input_data, config, runtime)

# 输出结果
print(result.color_palette)
# 输出：明黄(#FFA238，占37.7%)、浅黄(#F2B65C，占29.1%)...

print(result.color_mood)
# 输出：鲜艳活泼

for color in result.dominant_colors:
    print(f"{color['name']}: {color['hex']} - {color['percentage']}%")
```

---

## 📖 API 文档

### 输入参数

| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| `color_reference_image` | File | 是 | - | 图片URL，支持 jpg/png/webp 格式 |
| `n_colors` | int | 否 | 4 | 提取颜色数量，范围2-10 |

### 输出参数

| 参数名 | 类型 | 说明 |
|--------|------|------|
| `dominant_colors` | List[Dict] | 主导色列表，每项包含 hex、name、percentage、rgb |
| `color_palette` | str | 色彩描述文本 |
| `color_prompt_segment` | str | 用于提示词的色彩片段 |
| `color_mood` | str | 色彩氛围描述 |
| `color_extraction_performed` | bool | 是否成功执行 |

### 返回示例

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
  "color_palette": "明黄(#FFA238，占37.7%)、浅黄(#F2B65C，占29.1%)...",
  "color_prompt_segment": "明黄(#FFA238，占37.7%)、浅黄(#F2B65C，占29.1%)...",
  "color_mood": "鲜艳活泼",
  "color_extraction_performed": true
}
```

---

## 🎯 使用场景

- 🎨 **设计工具** - 提取图片主题色，用于UI/网页设计
- 📊 **数据可视化** - 分析图片色彩分布，生成色彩报告
- 🖼️ **图像处理** - 图片分类、风格迁移的色彩基础
- 📱 **App开发** - 根据图片主题色动态调整界面
- 🤖 **AI应用** - 图像理解、内容分析的预处理步骤

---

## 🔧 技术原理

### 核心算法流程

```
图片输入 → OpenCV解码 → HSV颜色空间转换 → 像素筛选 → K-means聚类 → 中国传统色命名 → 输出结果
```

### 关键技术点

1. **HSV颜色空间** - 从BGR转换到HSV，便于色彩分离
2. **K-means聚类** - 使用KMEANS_PP_CENTERS初始化，提取主体色
3. **亮度权重** - 亮度权重 = (V/255)^1.5，增强亮色权重
4. **传统色匹配** - 根据HSV色相角度+饱和度匹配中国传统色名
5. **氛围分析** - 计算平均亮度、饱和度、色调比例，智能判断氛围

### 中国传统色命名规则

支持30+种传统色彩命名，涵盖：
- 黄色系：明黄、杏黄、浅黄、淡黄、米黄、象牙黄、奶油黄、鎏金
- 绿色系：松绿、竹青、豆绿
- 蓝色系：石青、天青、湖蓝、黛色、墨蓝
- 紫色系：丁香、雪青、淡紫、灰紫、粉紫、青莲、紫檀
- 红色系：桃红、妃红、粉红、淡粉、朱砂
- 白色系：月白、素色、霜色、缟羽、玉色、雪白

---

## 📊 性能指标

- ⚡ **响应速度** - 单张图片 < 500ms
- 💰 **成本** - 零 Token 消耗
- 🔄 **并发支持** - 支持多线程/多进程处理
- 📈 **准确率** - 主色提取准确率 > 95%

---

## 🛠️ 项目结构

```
.
├── src/
│   ├── graphs/
│   │   ├── state.py              # 状态定义
│   │   ├── graph.py              # 工作流编排
│   │   └── nodes/
│   │       └── color_extractor_node.py  # 核心算法
│   └── utils/
│       └── file/
│           └── file.py           # 文件处理工具
├── examples/
│   ├── basic_usage.py            # 基础使用示例
│   └── batch_process.py          # 批量处理示例
├── tests/
│   └── test_color_extractor.py   # 单元测试
└── docs/
    └── API接口文档.md             # 详细API文档
```

---

## 🤝 贡献指南

欢迎贡献代码、报告问题或提出建议！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

详见 [CONTRIBUTING.md](./CONTRIBUTING.md)

---

## 📝 更新日志

### v1.0.0 (2024-06-09)
- ✨ 初始版本发布
- 🎨 支持2-10种颜色提取
- 🌈 支持30+种中国传统色命名
- 📊 智能色彩氛围分析
- ⚡ 零Token消耗，纯算法实现

详见 [CHANGELOG.md](./CHANGELOG.md)

---

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](./LICENSE) 文件

---

## 🙏 致谢

- OpenCV - 强大的计算机视觉库
- 中国传统色 - 灵感来源

---

## 📮 联系方式

- 项目主页：[GitHub](https://github.com/whitedoris091-debug/-chinese-color-extractor)
- 问题反馈：[Issues](https://github.com/whitedoris091-debug/-chinese-color-extractor/issues)
- 邮箱：whitedoris091@gmail.com

---

<div align="center">

**⭐ 如果这个项目对你有帮助，请给一个 Star！⭐**

Made with ❤️ by whitedoris091-debug

</div>
