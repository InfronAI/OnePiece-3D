const cards = [
  {
    "code": "F1",
    "group": "冰的生长",
    "title": "冰羽蔓延",
    "kind": "能力特效",
    "note": "沿甲板木纹横向生长，冰羽尖端先亮起来。",
    "medium": "写实电影",
    "engine": "seedream",
    "model": "bytedance/seedream-4.5/text-to-image",
    "output": "canvas_media/PH_art02_F1_冰羽蔓延_能力特效.jpg",
    "cost_usd": "0.04",
    "size": [
      2848,
      1600
    ],
    "upstream": "byteplus"
  },
  {
    "code": "F2",
    "group": "冰的生长",
    "title": "蓝白冰刃",
    "kind": "能力特效",
    "note": "保留三根长刃，观察近大远小的透视。",
    "medium": "赛璐璐",
    "engine": "banana",
    "model": "google/nano-banana-pro/text-to-image",
    "output": "canvas_media/PH_art02_F2_蓝白冰刃_能力特效.png",
    "cost_usd": "0.111125",
    "size": [
      1376,
      768
    ],
    "upstream": "google-vertex"
  },
  {
    "code": "F3",
    "group": "冰的生长",
    "title": "凝浪如山",
    "kind": "能力特效",
    "note": "让冰的轮廓保留海浪卷曲的重量。",
    "medium": "木刻版画",
    "engine": "gpt",
    "model": "openai/gpt-image-2/text-to-image",
    "output": "canvas_media/PH_art02_F3_凝浪如山_能力特效.png",
    "cost_usd": "0.03478",
    "size": [
      2048,
      1152
    ],
    "upstream": "Azure"
  },
  {
    "code": "G1",
    "group": "熔岩的重量",
    "title": "暗壳红脉",
    "kind": "能力特效",
    "note": "用少量橙红裂隙交代积热，表面压暗。",
    "medium": "写实电影",
    "engine": "seedream",
    "model": "bytedance/seedream-4.5/text-to-image",
    "output": "canvas_media/PH_art02_G1_暗壳红脉_能力特效.jpg",
    "cost_usd": "0.04",
    "size": [
      2848,
      1600
    ],
    "upstream": "byteplus"
  },
  {
    "code": "G2",
    "group": "熔岩的重量",
    "title": "赤焰甩尾",
    "kind": "能力特效",
    "note": "熔岩像被甩出去的长鞭，末端分叉。",
    "medium": "赛璐璐",
    "engine": "banana",
    "model": "google/nano-banana-pro/text-to-image",
    "output": "canvas_media/PH_art02_G2_赤焰甩尾_能力特效.png",
    "cost_usd": "0.111898",
    "size": [
      1376,
      768
    ],
    "upstream": "google-vertex"
  },
  {
    "code": "G3",
    "group": "熔岩的重量",
    "title": "玄武熔潮",
    "kind": "能力特效",
    "note": "把熔岩压成一排排推进的黑色岩墙。",
    "medium": "木刻版画",
    "engine": "gpt",
    "model": "openai/gpt-image-2/text-to-image",
    "output": "canvas_media/PH_art02_G3_玄武熔潮_能力特效.png",
    "cost_usd": "0.03476",
    "size": [
      2048,
      1152
    ],
    "upstream": "Azure"
  },
  {
    "code": "H1",
    "group": "冰火碰撞",
    "title": "触点白汽",
    "kind": "打斗节奏",
    "note": "极近景先看拳掌接触，蒸汽只开一道缝。",
    "medium": "写实电影",
    "engine": "seedream",
    "model": "bytedance/seedream-4.5/text-to-image",
    "output": "canvas_media/PH_art02_H1_触点白汽_打斗节奏.jpg",
    "cost_usd": "0.04",
    "size": [
      2848,
      1600
    ],
    "upstream": "byteplus"
  },
  {
    "code": "H2",
    "group": "冰火碰撞",
    "title": "黑白撞帧",
    "kind": "打斗节奏",
    "note": "收掉颜色，用反白的剪影打出停顿。",
    "medium": "赛璐璐",
    "engine": "banana",
    "model": "google/nano-banana-pro/text-to-image",
    "output": "canvas_media/PH_art02_H2_黑白撞帧_打斗节奏.png",
    "cost_usd": "0.111779",
    "size": [
      1376,
      768
    ],
    "upstream": "google-vertex"
  },
  {
    "code": "H3",
    "group": "冰火碰撞",
    "title": "潮汐裂环",
    "kind": "打斗节奏",
    "note": "俯视全岛，用一圈断裂的白浪表现余震。",
    "medium": "木刻版画",
    "engine": "gpt",
    "model": "openai/gpt-image-2/text-to-image",
    "output": "canvas_media/PH_art02_H3_潮汐裂环_打斗节奏.png",
    "cost_usd": "0.034768",
    "size": [
      2048,
      1152
    ],
    "upstream": "Azure"
  },
  {
    "code": "I1",
    "group": "人物表情与光位",
    "title": "青雉 · 倦意",
    "kind": "人物造型",
    "note": "冰光从下颌反上来，眼神往画外走。",
    "medium": "写实电影",
    "engine": "seedream",
    "model": "bytedance/seedream-4.5/text-to-image",
    "output": "canvas_media/PH_art02_I1_青雉_倦意_人物造型.jpg",
    "cost_usd": "0.04",
    "size": [
      2848,
      1600
    ],
    "upstream": "byteplus"
  },
  {
    "code": "I2",
    "group": "人物表情与光位",
    "title": "赤犬 · 克制",
    "kind": "人物造型",
    "note": "把表情压在帽檐下面，只抬起一侧眼睛。",
    "medium": "赛璐璐",
    "engine": "banana",
    "model": "google/nano-banana-pro/text-to-image",
    "output": "canvas_media/PH_art02_I2_赤犬_克制_人物造型.png",
    "cost_usd": "0.111771",
    "size": [
      1376,
      768
    ],
    "upstream": "google-vertex"
  },
  {
    "code": "I3",
    "group": "人物表情与光位",
    "title": "同袍 · 决裂",
    "kind": "人物造型",
    "note": "把两张侧脸拉到同一高度，中间留一道海峡。",
    "medium": "木刻版画",
    "engine": "gpt",
    "model": "openai/gpt-image-2/text-to-image",
    "output": "canvas_media/PH_art02_I3_同袍_决裂_人物造型.png",
    "cost_usd": "0.034952",
    "size": [
      2048,
      1152
    ],
    "upstream": "Azure"
  }
];
