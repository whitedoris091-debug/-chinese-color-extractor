"""
色彩提取节点 - 基于OpenCV算法提取主体颜色
"""
import os
import io
import cv2
import numpy as np
import requests
import logging
from typing import List, Dict, Optional
from collections import Counter
from PIL import Image
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from utils.file.file import File
from graphs.state import ColorExtractorInput, ColorExtractorOutput

logger = logging.getLogger(__name__)


def rgb_to_hex(r: int, g: int, b: int) -> str:
    """RGB转HEX"""
    return f"#{r:02X}{g:02X}{b:02X}"


def get_chinese_color_name(h: int, s: int, v: int, existing_names: set = None) -> str:
    """
    根据HSV获取中国传统色名，避免重复命名
    
    OpenCV中H范围是0-180，S和V范围是0-255
    existing_names: 已使用的颜色名称集合，用于避免重复
    """
    if existing_names is None:
        existing_names = set()
    
    # 极暗色
    if v < 30:
        if v < 15:
            return "玄色" if "玄色" not in existing_names else "墨色"
        else:
            return "墨色" if "墨色" not in existing_names else "玄色"
    
    # 低饱和度（灰色系）- 更细分
    if s < 15:
        if v > 240:
            candidates = ["雪白", "霜色", "月白"]
        elif v > 220:
            candidates = ["月白", "素色", "缟羽"]
        elif v > 200:
            candidates = ["素色", "银白", "鱼肚白"]
        elif v > 180:
            candidates = ["灰白", "银灰", "青灰"]
        elif v > 150:
            candidates = ["素灰", "浅灰", "淡墨"]
        elif v > 120:
            candidates = ["灰色", "苍色", "玄灰"]
        else:
            candidates = ["玄色", "墨色", "漆黑"]
        
        # 选择第一个未被使用的名称
        for name in candidates:
            if name not in existing_names:
                return name
        # 如果都已被使用，添加编号
        return candidates[0]
    
    # 转换H到0-360度便于理解
    h_deg = h * 2  # OpenCV H*2 = 实际色相角度
    
    # 黄色系 (25°-55°) - 更细分
    if 25 <= h_deg <= 55:
        if v > 220:  # 极高亮度
            if s > 220:
                candidates = ["鎏金", "赤金", "黄金"]
            elif s > 200:
                candidates = ["明黄", "鹅黄", "藤黄"]
            elif s > 170:
                candidates = ["杏黄", "淡黄", "米黄"]
            elif s > 100:
                candidates = ["浅黄", "象牙黄", "奶油黄"]
            else:
                candidates = ["月白", "素色", "银白"]
        elif v > 200:  # 高亮度
            if s > 210:
                candidates = ["鎏金", "橘黄", "姜黄"]
            elif s > 170:
                candidates = ["明黄", "藤黄", "鹅黄"]
            elif s > 60:
                candidates = ["杏黄", "浅黄", "米黄"]
            else:
                candidates = ["月白", "素色", "银白"]
        elif v > 150:  # 中亮度
            if s > 150:
                candidates = ["藤黄", "姜黄", "土黄"]
            elif s > 100:
                candidates = ["秋香", "深黄", "赭黄"]
            else:
                candidates = ["黄褐", "棕黄", "驼色"]
        else:  # 低亮度
            if s > 100:
                candidates = ["深黄", "褐黄", "土黄"]
            else:
                candidates = ["秋香", "黄棕", "驼色"]
        
        for name in candidates:
            if name not in existing_names:
                return name
        return candidates[0]
    
    # 绿色系 (60°-150°) - 更细分
    if 60 <= h_deg <= 150:
        if v > 200:
            if s > 150:
                candidates = ["松绿", "翠绿", "嫩绿"]
            elif s > 100:
                candidates = ["豆绿", "浅绿", "淡绿"]
            else:
                candidates = ["玉色", "青白", "淡青"]
        elif v > 150:
            if s > 150:
                candidates = ["竹青", "青绿", "碧绿"]
            elif s > 100:
                candidates = ["松绿", "草绿", "柳绿"]
            else:
                candidates = ["豆绿", "浅绿", "淡青"]
        elif v > 100:
            if s > 100:
                candidates = ["竹青", "深绿", "墨绿"]
            else:
                candidates = ["灰绿", "青灰", "苍绿"]
        else:
            candidates = ["深绿", "墨绿", "黛绿"]
        
        for name in candidates:
            if name not in existing_names:
                return name
        return candidates[0]
    
    # 青蓝色系 (180°-240°) - 更细分
    if 180 <= h_deg <= 240:
        if v > 220:
            if s > 150:
                candidates = ["石青", "群青", "靛青"]
            elif s > 80:
                candidates = ["天青", "湖蓝", "碧蓝"]
            else:
                candidates = ["月白", "素色", "霜色"]
        elif v > 180:
            if s > 150:
                candidates = ["石青", "钴蓝", "蔚蓝"]
            elif s > 80:
                candidates = ["天青", "湖蓝", "浅蓝"]
            else:
                candidates = ["淡蓝", "灰蓝", "青灰"]
        elif v > 150:
            if s > 80:
                candidates = ["黛色", "藏蓝", "深蓝"]
            else:
                candidates = ["灰蓝", "青灰", "浅灰"]
        else:
            candidates = ["黛色", "墨蓝", "深蓝"]
        
        for name in candidates:
            if name not in existing_names:
                return name
        return candidates[0]
    
    # 蓝紫色系 (240°-270°) - 更细分
    if 240 <= h_deg <= 270:
        if v > 220:
            if s > 120:
                candidates = ["靛青", "蓝紫", "青莲"]
            elif s > 80:
                candidates = ["藤紫", "淡紫", "浅紫"]
            else:
                candidates = ["丁香", "雪青", "淡紫"]
        elif v > 200:
            if s > 100:
                candidates = ["靛青", "蓝紫", "青莲"]
            elif s > 80:
                candidates = ["丁香", "藤紫", "淡紫"]
            else:
                candidates = ["淡紫", "雪青", "浅紫"]
        elif v > 150:
            if s > 100:
                candidates = ["青莲", "紫蓝", "深紫"]
            elif s > 80:
                candidates = ["藤紫", "丁香", "淡紫"]
            else:
                candidates = ["灰紫", "淡紫", "浅紫"]
        else:
            if s > 80:
                candidates = ["墨紫", "深紫", "暗紫"]
            else:
                candidates = ["灰紫", "暗紫", "深灰"]
        
        for name in candidates:
            if name not in existing_names:
                return name
        return candidates[0]
    
    # 紫色系 (270°-330°) - 更细分
    if 270 <= h_deg <= 330:
        if v > 220:
            if s > 150:
                candidates = ["青莲", "紫红", "深紫"]
            elif s > 100:
                candidates = ["紫罗兰", "淡紫", "浅紫"]
            else:
                candidates = ["桃红", "粉红", "淡粉"]
        elif v > 200:
            if s > 120:
                candidates = ["青莲", "紫红", "深紫"]
            elif s > 100:
                candidates = ["紫罗兰", "淡紫", "浅紫"]
            else:
                candidates = ["桃红", "粉红", "淡粉"]
        elif v > 150:
            if s > 120:
                candidates = ["紫檀", "深紫", "暗紫"]
            elif s > 100:
                candidates = ["妃红", "紫红", "玫红"]
            else:
                candidates = ["粉紫", "淡紫", "浅紫"]
        else:
            if s > 100:
                candidates = ["紫檀", "暗紫", "深紫"]
            else:
                candidates = ["灰紫", "暗紫", "紫灰"]
        
        for name in candidates:
            if name not in existing_names:
                return name
        return candidates[0]
    
    # 红色系 (330°-30°) - 更细分
    if h_deg >= 330 or h_deg <= 30:
        if v > 220:
            if s > 150:
                candidates = ["朱砂", "大红", "正红"]
            elif s > 100:
                candidates = ["妃红", "橘红", "橙红"]
            else:
                candidates = ["桃红", "粉红", "淡粉"]
        elif v > 200:
            if s > 120:
                candidates = ["朱砂", "深红", "赤红"]
            elif s > 100:
                candidates = ["妃红", "橘红", "朱红"]
            else:
                candidates = ["桃红", "粉红", "淡粉"]
        elif v > 150:
            if s > 100:
                candidates = ["朱砂", "深红", "酱红"]
            else:
                candidates = ["粉红", "淡红", "浅红"]
        else:
            if s > 100:
                candidates = ["深红", "酱红", "暗红"]
            else:
                candidates = ["暗红", "深红", "红褐"]
        
        for name in candidates:
            if name not in existing_names:
                return name
        return candidates[0]
    
    return "彩色"


def extract_dominant_colors(image_bytes: bytes, n_colors: int = 5) -> List[Dict]:
    """
    提取图片的主要颜色 - 高亮度优先策略
    """
    # 解码图片
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if img is None:
        return []
    
    h, w = img.shape[:2]
    total_pixels = h * w
    
    # 转换到HSV颜色空间
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h_ch, s_ch, v_ch = cv2.split(hsv)
    
    results = []
    
    # 1. 提取高亮度主体色
    bright_mask = (v_ch > 160) & (s_ch > 20)
    bright_pixels = hsv[bright_mask]
    
    if len(bright_pixels) > total_pixels * 0.01:
        data = bright_pixels.astype(np.float32)
        v_values = data[:, 2]
        weights = (v_values / 255.0) ** 1.5
        weighted_data = np.repeat(data, np.maximum(1, (weights * 3).astype(int)), axis=0)
        
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
        # 根据需要的颜色数量调整k值，确保能提取到足够的颜色
        # k值至少为用户要求的颜色数量，再多加2-3个作为冗余
        # 如果颜色集中度很高（某个颜色占比>50%），需要更大的k值来细分
        min_k = max(n_colors, 3)
        # 根据数据量自适应调整k值，确保能产生足够的颜色簇
        max_k = max(n_colors + 5, len(weighted_data) // 100)
        k = min(min_k, max_k, 15)  # 限制最大值为15，避免过度聚类
        
        try:
            _, labels, centers = cv2.kmeans(weighted_data.astype(np.float32), k, None, criteria, 10, cv2.KMEANS_PP_CENTERS)
            
            label_counts = Counter(labels.flatten())
            total_labels = len(labels)
            
            for label, center in enumerate(centers):
                count = label_counts.get(label, 0)
                pct = count / total_labels * 100
                # 大幅降低阈值，让更多颜色被保留
                # 只有占比极小(< 0.1%)的颜色才过滤
                if pct < 0.1:
                    continue
                
                h_val, s_val, v_val = int(center[0]), int(center[1]), int(center[2])
                
                # 亮度提升
                if v_val < 240:
                    v_val = min(255, int(v_val * 1.2 + 30))
                
                hsv_color = np.uint8([[[h_val, s_val, v_val]]])
                bgr = cv2.cvtColor(hsv_color, cv2.COLOR_HSV2BGR)[0][0]
                r, g, b = int(bgr[2]), int(bgr[1]), int(bgr[0])
                
                results.append({
                    "hex": rgb_to_hex(r, g, b),
                    "name": get_chinese_color_name(h_val, s_val, v_val),
                    "percentage": round(pct, 1),
                    "rgb": [r, g, b]
                })
        except Exception as e:
            logger.warning(f"聚类失败: {e}")
    
    # 2. 提取高亮度低饱和度色（月白）
    white_mask = (v_ch > 200) & (s_ch < 30)
    white_pixels = hsv[white_mask]
    
    if len(white_pixels) > total_pixels * 0.02:
        avg_h = int(np.mean(white_pixels[:, 0]))
        avg_s = int(np.mean(white_pixels[:, 1]))
        avg_v = int(np.mean(white_pixels[:, 2]))
        
        hsv_color = np.uint8([[[avg_h, avg_s, avg_v]]])
        bgr = cv2.cvtColor(hsv_color, cv2.COLOR_HSV2BGR)[0][0]
        r, g, b = int(bgr[2]), int(bgr[1]), int(bgr[0])
        
        results.append({
            "hex": rgb_to_hex(r, g, b),
            "name": "月白",
            "percentage": round(len(white_pixels) / total_pixels * 100, 1),
            "rgb": [r, g, b]
        })
    
    # 3. 提取点缀色（绿、蓝、紫等）- 更细分
    hue_ranges = [
        ("松绿", 35, 60),
        ("翠绿", 60, 85),
        ("青绿", 85, 110),
        ("石青", 110, 130),
        ("青莲", 130, 145),
        ("紫罗兰", 145, 165),
    ]
    
    for color_name, h_min, h_max in hue_ranges:
        mask = (h_ch >= h_min) & (h_ch < h_max) & (s_ch > 25) & (v_ch > 50)
        pixels = hsv[mask]
        
        if len(pixels) < total_pixels * 0.001:
            continue
        
        avg_h = int(np.mean(pixels[:, 0]))
        avg_s = int(np.mean(pixels[:, 1]))
        avg_v = int(np.mean(pixels[:, 2]))
        
        if avg_v < 150:
            avg_v = min(255, int(avg_v * 1.2))
        
        hsv_color = np.uint8([[[avg_h, avg_s, avg_v]]])
        bgr = cv2.cvtColor(hsv_color, cv2.COLOR_HSV2BGR)[0][0]
        r, g, b = int(bgr[2]), int(bgr[1]), int(bgr[0])
        
        results.append({
            "hex": rgb_to_hex(r, g, b),
            "name": get_chinese_color_name(avg_h, avg_s, avg_v, set()),
            "percentage": round(len(pixels) / total_pixels * 100, 1),
            "rgb": [r, g, b]
        })
    
    # 按占比排序并去重
    results.sort(key=lambda x: x["percentage"], reverse=True)
    
    # 去重策略：优先保证颜色数量，适度放宽去重条件
    seen_hex = set()
    seen_names = set()
    unique_results = []
    
    for r in results:
        # 如果hex已存在，跳过
        if r["hex"] in seen_hex:
            continue
        
        # 如果颜色名称已存在，尝试重新命名
        if r["name"] in seen_names:
            # 提取HSV值重新命名
            rgb = r["rgb"]
            bgr = np.uint8([[[rgb[2], rgb[1], rgb[0]]]])
            hsv_color = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)[0][0]
            h_val, s_val, v_val = int(hsv_color[0]), int(hsv_color[1]), int(hsv_color[2])
            
            # 使用已使用的名称集合重新命名
            new_name = get_chinese_color_name(h_val, s_val, v_val, seen_names)
            r["name"] = new_name
        
        # 如果新名称也重复了，但颜色数量还不够，添加序号后缀
        if r["name"] in seen_names and len(unique_results) < n_colors:
            # 添加序号区分
            counter = 2
            while f"{r['name']}{counter}" in seen_names:
                counter += 1
            r["name"] = f"{r['name']}{counter}"
        
        # 如果还是重复，跳过这个颜色
        if r["name"] in seen_names:
            continue
        
        seen_hex.add(r["hex"])
        seen_names.add(r["name"])
        unique_results.append(r)
        
        # 如果已经达到要求的数量，提前结束
        if len(unique_results) >= n_colors:
            break
    
    return unique_results[:n_colors]


def generate_color_description(colors: List[Dict]) -> str:
    """生成色彩描述文本"""
    if not colors:
        return ""
    
    parts = []
    for c in colors:
        parts.append(f"{c['name']}({c['hex']}，占{c['percentage']}%)")
    
    return "、".join(parts)


def analyze_color_mood(colors: List[Dict]) -> str:
    """
    分析色彩氛围
    
    基于颜色的亮度、饱和度、色相特征判断整体色彩氛围
    """
    if not colors:
        return ""
    
    # 计算加权平均亮度和饱和度
    total_percentage = sum(c['percentage'] for c in colors)
    if total_percentage == 0:
        return ""
    
    # 从RGB值计算亮度和饱和度
    total_brightness = 0.0
    total_saturation = 0.0
    warm_ratio = 0.0  # 暖色比例
    cool_ratio = 0.0  # 冷色比例
    
    for color in colors:
        r, g, b = color['rgb']
        percentage = color['percentage']
        
        # 计算亮度 (0-255)
        brightness = (r * 0.299 + g * 0.587 + b * 0.114) / 255.0
        total_brightness += brightness * percentage
        
        # 计算饱和度
        max_val = max(r, g, b) / 255.0
        min_val = min(r, g, b) / 255.0
        if max_val == 0:
            saturation = 0
        else:
            saturation = (max_val - min_val) / max_val
        total_saturation += saturation * percentage
        
        # 判断色相（暖色/冷色）
        # 暖色：红、橙、黄（色相0-60度）
        # 冷色：蓝、青、紫（色相180-300度）
        # 中性色：绿（60-180度）
        h, s, v = rgb_to_hsv(r, g, b)
        h_deg = h * 2  # 转换为0-360度
        
        if (h_deg >= 0 and h_deg < 60) or (h_deg >= 330 and h_deg <= 360):
            # 红色、橙色、黄色 - 暖色
            warm_ratio += percentage
        elif h_deg >= 180 and h_deg < 300:
            # 蓝色、青色、紫色 - 冷色
            cool_ratio += percentage
    
    # 归一化
    avg_brightness = total_brightness / total_percentage
    avg_saturation = total_saturation / total_percentage
    warm_ratio = warm_ratio / total_percentage
    cool_ratio = cool_ratio / total_percentage
    
    # 判断色彩氛围
    # 亮度分类
    if avg_brightness > 0.7:
        brightness_level = "明亮"
    elif avg_brightness > 0.5:
        brightness_level = "柔和"
    else:
        brightness_level = "深邃"
    
    # 饱和度分类
    if avg_saturation > 0.6:
        saturation_level = "鲜艳"
    elif avg_saturation > 0.3:
        saturation_level = "淡雅"
    else:
        saturation_level = "素净"
    
    # 色调分类
    if warm_ratio > 0.6:
        tone = "温暖"
    elif cool_ratio > 0.6:
        tone = "清冷"
    else:
        tone = "中性"
    
    # 组合色彩氛围
    # 高亮度 + 高饱和度 + 暖色 = 鲜艳活泼
    if avg_brightness > 0.7 and avg_saturation > 0.6 and warm_ratio > 0.5:
        return "鲜艳活泼"
    
    # 高亮度 + 中低饱和度 = 清新淡雅
    if avg_brightness > 0.7 and avg_saturation <= 0.4:
        return "清新淡雅"
    
    # 高亮度 + 暖色调 = 明亮温暖
    if avg_brightness > 0.65 and warm_ratio > 0.5:
        return "明亮温暖"
    
    # 高亮度 + 冷色调 = 明净清冷
    if avg_brightness > 0.65 and cool_ratio > 0.5:
        return "明净清冷"
    
    # 中亮度 + 低饱和度 + 暖色 = 温馨柔和
    if 0.4 < avg_brightness <= 0.7 and avg_saturation <= 0.4 and warm_ratio > 0.4:
        return "温馨柔和"
    
    # 中亮度 + 冷色调 = 沉静优雅
    if 0.4 < avg_brightness <= 0.7 and cool_ratio > 0.5:
        return "沉静优雅"
    
    # 中亮度 + 高饱和度 = 浓郁饱满
    if 0.4 < avg_brightness <= 0.7 and avg_saturation > 0.6:
        return "浓郁饱满"
    
    # 低亮度 + 高饱和度 = 深邃神秘
    if avg_brightness <= 0.4 and avg_saturation > 0.5:
        return "深邃神秘"
    
    # 低亮度 + 低饱和度 = 低调沉稳
    if avg_brightness <= 0.4 and avg_saturation <= 0.4:
        return "低调沉稳"
    
    # 默认组合
    return f"{brightness_level}{tone}"


def rgb_to_hsv(r: int, g: int, b: int) -> tuple:
    """RGB转HSV（OpenCV范围：H=0-180, S=0-255, V=0-255）"""
    rgb = np.uint8([[[r, g, b]]])
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    return int(hsv[0][0][0]), int(hsv[0][0][1]), int(hsv[0][0][2])


def color_extractor_node(
    state: ColorExtractorInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ColorExtractorOutput:
    """
    色彩提取节点 - 基于OpenCV算法提取主体颜色
    
    title: 色彩提取节点
    desc: 从参考图片中提取主体颜色，返回色彩描述和主色列表
    """
    ctx = runtime.context
    
    color_reference_image = state.color_reference_image
    dominant_colors = []
    color_palette = ""
    
    if not color_reference_image or not color_reference_image.url:
        logger.info("[色彩提取] 无颜色参考图，跳过")
        return ColorExtractorOutput(
            dominant_colors=[],
            color_palette="",
            color_prompt_segment="",
            color_mood="",
            color_extraction_performed=False
        )
    
    try:
        logger.info(f"[色彩提取] 下载图片: {color_reference_image.url[:50]}...")
        logger.info(f"[色彩提取] 提取颜色数量: {state.n_colors}")
        response = requests.get(color_reference_image.url, timeout=30)
        image_bytes = response.content
        
        colors = extract_dominant_colors(image_bytes, n_colors=state.n_colors)
        
        if colors:
            dominant_colors = colors
            color_palette = generate_color_description(colors)
            logger.info(f"[色彩提取] 成功: {color_palette}")
        
    except Exception as e:
        logger.error(f"[色彩提取] 失败: {e}")
    
    extraction_success = len(dominant_colors) > 0
    
    # 分析色彩氛围
    color_mood = analyze_color_mood(dominant_colors) if extraction_success else ""
    
    return ColorExtractorOutput(
        dominant_colors=dominant_colors,
        color_palette=color_palette,
        color_prompt_segment=color_palette,
        color_mood=color_mood,
        color_extraction_performed=extraction_success
    )
