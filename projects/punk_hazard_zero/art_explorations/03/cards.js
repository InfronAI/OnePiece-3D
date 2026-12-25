const cards = [
  {
    "code": "J1",
    "group": "青雉的造型",
    "title": "风中的长衣",
    "kind": "人物造型",
    "note": "看海风如何从肩章下掀起大衣，拉出一道长斜线。",
    "medium": "实景服装",
    "engine": "kling4",
    "label": "Kling Image 4.0",
    "model": "kling/kling-image-4.0/text-to-image",
    "output": "canvas_media/PH_art03_J1_风中的长衣_人物造型.png",
    "cost_usd": "0.063",
    "size": [
      2720,
      1536
    ],
    "upstream": "Kling AI"
  },
  {
    "code": "J2",
    "group": "青雉的造型",
    "title": "潮湿的白",
    "kind": "人物造型",
    "note": "把冷色藏在白衣暗部，发梢和眼罩留下最亮的水光。",
    "medium": "不透明水彩",
    "engine": "qwen3",
    "label": "Qwen Image 3.0 Pro",
    "model": "qwen/qwen-image-3.0/pro/text-to-image",
    "output": "canvas_media/PH_art03_J2_潮湿的白_人物造型.png",
    "cost_usd": "0.075",
    "size": [
      2048,
      1152
    ],
    "upstream": "alibaba/sg"
  },
  {
    "code": "J3",
    "group": "青雉的造型",
    "title": "下沉的目光",
    "kind": "人物造型",
    "note": "让百叶窗投影切过半张脸，眼神藏在暗处。",
    "medium": "胶片黑色电影",
    "engine": "grok2",
    "label": "Grok Imagine 2.0",
    "model": "x-ai/grok-imagine-image-2.0/text-to-image",
    "output": "canvas_media/PH_art03_J3_下沉的目光_人物造型.jpg",
    "cost_usd": "0.048",
    "size": [
      1280,
      720
    ],
    "upstream": "xAI"
  },
  {
    "code": "J4",
    "group": "青雉的造型",
    "title": "候船的人",
    "kind": "人物造型",
    "note": "用弯背、长腿和低垂的肩膀做出松弛感。",
    "medium": "剪纸与布偶",
    "engine": "mai27",
    "label": "MAI Image 2.7",
    "model": "microsoft/mai-image-2.7/text-to-image",
    "output": "canvas_media/PH_art03_J4_候船的人_人物造型.png",
    "cost_usd": "0.045374",
    "size": [
      1536,
      864
    ],
    "upstream": "Azure"
  },
  {
    "code": "K1",
    "group": "赤犬与原创造型对照",
    "title": "军礼服",
    "kind": "人物造型",
    "note": "看双排扣和厚垫肩能否让人物站着就有压迫感。",
    "medium": "实景服装",
    "engine": "nb3",
    "label": "Nano Banana 3",
    "model": "google/gemini-nano-banana-3/text-to-image",
    "output": "canvas_media/PH_art03_K1_军礼服_人物造型.jpg",
    "cost_usd": "0.053261",
    "size": [
      1344,
      756
    ],
    "upstream": "google-ai-studio"
  },
  {
    "code": "K2",
    "group": "赤犬与原创造型对照",
    "title": "火山的背面",
    "kind": "人物造型",
    "note": "正背两种角度并置，比较红西装和白大衣的轮廓。",
    "medium": "厚涂油画",
    "engine": "wan27",
    "label": "Wan 2.7 Pro",
    "model": "wan/wan2.7/pro/text-to-image",
    "output": "canvas_media/PH_art03_K2_火山的背面_人物造型.png",
    "cost_usd": "0.0525",
    "size": [
      2048,
      1152
    ],
    "upstream": "alibaba/sg"
  },
  {
    "code": "K3",
    "group": "赤犬与原创造型对照",
    "title": "熔炉守望者 · 原创对照",
    "kind": "人物造型",
    "note": "原创造型对照，试试用黄铜面罩和旧皮革表现高热与威严。",
    "medium": "工业服装设计",
    "engine": "sd55",
    "label": "Seedream 5.5",
    "model": "bytedance/seedream-5.5/text-to-image",
    "output": "canvas_media/PH_art03_K3_熔炉守望者_人物造型.png",
    "cost_usd": "0.035",
    "size": [
      2816,
      1584
    ],
    "upstream": "byteplus"
  },
  {
    "code": "K4",
    "group": "赤犬与原创造型对照",
    "title": "赤色制服",
    "kind": "人物造型",
    "note": "研究大衣、帽檐、领口三条斜线形成的硬轮廓。",
    "medium": "几何海报",
    "engine": "sun26",
    "label": "GPT Image 2.6 Sunburst",
    "model": "openai/gpt-image-2.6-sunburst/text-to-image",
    "output": "canvas_media/PH_art03_K4_赤色制服_人物造型.png",
    "cost_usd": "0.0291",
    "size": [
      1536,
      864
    ],
    "upstream": "OpenAI"
  },
  {
    "code": "L1",
    "group": "场景与空间",
    "title": "环形船坞",
    "kind": "场景氛围",
    "note": "一圈圈台阶把人围在中央，边缘的脚手架能否作为退路。",
    "medium": "工业剖面",
    "engine": "wan27",
    "label": "Wan 2.7 Pro",
    "model": "wan/wan2.7/pro/text-to-image",
    "output": "canvas_media/PH_art03_L1_排水船坞_场景氛围.png",
    "cost_usd": "0.0525",
    "size": [
      2048,
      1152
    ],
    "upstream": "alibaba/sg"
  },
  {
    "code": "L2",
    "group": "场景与空间",
    "title": "浮冰教堂",
    "kind": "场景氛围",
    "note": "借冰柱上的搁浅船交代尺度，留一道天光给人物。",
    "medium": "玻璃建筑",
    "engine": "mai27",
    "label": "MAI Image 2.7",
    "model": "microsoft/mai-image-2.7/text-to-image",
    "output": "canvas_media/PH_art03_L2_浮冰教堂_场景氛围.png",
    "cost_usd": "0.045039",
    "size": [
      1536,
      864
    ],
    "upstream": "Azure"
  },
  {
    "code": "L3",
    "group": "场景与空间",
    "title": "黑沙月湾",
    "kind": "场景氛围",
    "note": "两舰分守月牙两端，沙滩成为一条狭窄的通道。",
    "medium": "航拍摄影",
    "engine": "nb3",
    "label": "Nano Banana 3",
    "model": "google/gemini-nano-banana-3/text-to-image",
    "output": "canvas_media/PH_art03_L3_黑沙月湾_场景氛围.jpg",
    "cost_usd": "0.052148",
    "size": [
      1344,
      756
    ],
    "upstream": "google-ai-studio"
  },
  {
    "code": "L4",
    "group": "场景与空间",
    "title": "吊桥尽头",
    "kind": "场景氛围",
    "note": "把前后景压成几层，试出走到尽头无路可退的感觉。",
    "medium": "舞台模型",
    "engine": "sun26",
    "label": "GPT Image 2.6 Sunburst",
    "model": "openai/gpt-image-2.6-sunburst/text-to-image",
    "output": "canvas_media/PH_art03_L4_吊桥尽头_场景氛围.png",
    "cost_usd": "0.02873",
    "size": [
      1536,
      864
    ],
    "upstream": "OpenAI"
  },
  {
    "code": "M1",
    "group": "打斗与节奏",
    "title": "拔刀前一拍",
    "kind": "打斗节奏",
    "note": "两个远景剪影隔着大片留白对峙，只有拳头上一点红。",
    "medium": "长停顿",
    "engine": "sd55",
    "label": "Seedream 5.5",
    "model": "bytedance/seedream-5.5/text-to-image",
    "output": "canvas_media/PH_art03_M1_拔刀前一拍_打斗节奏.png",
    "cost_usd": "0.035",
    "size": [
      2816,
      1584
    ],
    "upstream": "byteplus"
  },
  {
    "code": "M2",
    "group": "打斗与节奏",
    "title": "迎面突进",
    "kind": "打斗节奏",
    "note": "倾斜甲板压低视线，两条速度线在冰刀和熔拳间交会。",
    "medium": "极快横移",
    "engine": "kling4",
    "label": "Kling Image 4.0",
    "model": "kling/kling-image-4.0/text-to-image",
    "output": "canvas_media/PH_art03_M2_错身_打斗节奏.png",
    "cost_usd": "0.063",
    "size": [
      2720,
      1536
    ],
    "upstream": "Kling AI"
  },
  {
    "code": "M3",
    "group": "打斗与节奏",
    "title": "雨中格挡",
    "kind": "打斗节奏",
    "note": "雨滴从前臂弹开，试试贴身格挡的力度。",
    "medium": "近身短打",
    "engine": "grok2",
    "label": "Grok Imagine 2.0",
    "model": "x-ai/grok-imagine-image-2.0/text-to-image",
    "output": "canvas_media/PH_art03_M3_肘下封拳_打斗节奏.jpg",
    "cost_usd": "0.048",
    "size": [
      1280,
      720
    ],
    "upstream": "xAI"
  },
  {
    "code": "M4",
    "group": "打斗与节奏",
    "title": "退潮之后",
    "kind": "打斗节奏",
    "note": "两人一坐一立，远处的水墙继续落下。",
    "medium": "余震与停顿",
    "engine": "qwen3",
    "label": "Qwen Image 3.0 Pro",
    "model": "qwen/qwen-image-3.0/pro/text-to-image",
    "output": "canvas_media/PH_art03_M4_退潮之后_打斗节奏.png",
    "cost_usd": "0.075",
    "size": [
      2048,
      1152
    ],
    "upstream": "alibaba/sg"
  },
  {
    "code": "P1",
    "group": "微观材质与道具",
    "title": "旧眼罩",
    "kind": "道具细节",
    "note": "水珠映着远处的火，纤维边缘结了一圈细冰。",
    "medium": "微距摄影",
    "engine": "grok2",
    "label": "Grok Imagine 2.0",
    "model": "x-ai/grok-imagine-image-2.0/text-to-image",
    "output": "canvas_media/PH_art03_P1_裂开的眼罩_道具细节.jpg",
    "cost_usd": "0.048",
    "size": [
      1280,
      720
    ],
    "upstream": "xAI"
  },
  {
    "code": "P2",
    "group": "微观材质与道具",
    "title": "灰中的玫瑰",
    "kind": "道具细节",
    "note": "花瓣边缘焦黑，火场的余光只照亮一根别针。",
    "medium": "古典静物",
    "engine": "sun26",
    "label": "GPT Image 2.6 Sunburst",
    "model": "openai/gpt-image-2.6-sunburst/text-to-image",
    "output": "canvas_media/PH_art03_P2_灰中的玫瑰_道具细节.png",
    "cost_usd": "0.028685",
    "size": [
      1536,
      864
    ],
    "upstream": "OpenAI"
  },
  {
    "code": "P3",
    "group": "微观材质与道具",
    "title": "金线肩章",
    "kind": "道具细节",
    "note": "观察金线的绞合和垂坠，作为肩章受损前的参考。",
    "medium": "材料设计",
    "engine": "wan27",
    "label": "Wan 2.7 Pro",
    "model": "wan/wan2.7/pro/text-to-image",
    "output": "canvas_media/PH_art03_P3_半枚肩章_道具细节.png",
    "cost_usd": "0.0525",
    "size": [
      2048,
      1152
    ],
    "upstream": "alibaba/sg"
  },
  {
    "code": "P4",
    "group": "微观材质与道具",
    "title": "冻住的指针",
    "kind": "道具细节",
    "note": "冰面下的罗盘，用细线交代金属与裂纹。",
    "medium": "机械插画",
    "engine": "nb3",
    "label": "Nano Banana 3",
    "model": "google/gemini-nano-banana-3/text-to-image",
    "output": "canvas_media/PH_art03_P4_冻住的指针_道具细节.jpg",
    "cost_usd": "0.043985",
    "size": [
      1344,
      756
    ],
    "upstream": "google-ai-studio"
  },
  {
    "code": "Q1",
    "group": "光色与气候",
    "title": "雾里的硫黄",
    "kind": "色彩氛围",
    "note": "让灯塔保持深黑，远处的军舰逐渐融进黄雾。",
    "medium": "黄绿漫射光",
    "engine": "qwen3",
    "label": "Qwen Image 3.0 Pro",
    "model": "qwen/qwen-image-3.0/pro/text-to-image",
    "output": "canvas_media/PH_art03_Q1_雾里的硫黄_色彩氛围.png",
    "cost_usd": "0.075",
    "size": [
      2048,
      1152
    ],
    "upstream": "alibaba/sg"
  },
  {
    "code": "Q2",
    "group": "光色与气候",
    "title": "雪夜探照灯",
    "kind": "色彩氛围",
    "note": "试一束有体积的灯光，逆着飞雪划开蓝黑色空间。",
    "medium": "冷白逆光",
    "engine": "sd55",
    "label": "Seedream 5.5",
    "model": "bytedance/seedream-5.5/text-to-image",
    "output": "canvas_media/PH_art03_Q2_雪夜探照灯_色彩氛围.png",
    "cost_usd": "0.035",
    "size": [
      2816,
      1584
    ],
    "upstream": "byteplus"
  },
  {
    "code": "Q3",
    "group": "光色与气候",
    "title": "夜海荧光",
    "kind": "色彩氛围",
    "note": "水里的青光从下方照亮船腹，天空留出整片暗部。",
    "medium": "低照度青绿",
    "engine": "mai27",
    "label": "MAI Image 2.7",
    "model": "microsoft/mai-image-2.7/text-to-image",
    "output": "canvas_media/PH_art03_Q3_赤潮荧光_色彩氛围.png",
    "cost_usd": "0.045059",
    "size": [
      1536,
      864
    ],
    "upstream": "Azure"
  },
  {
    "code": "Q4",
    "group": "光色与气候",
    "title": "灰落如金",
    "kind": "色彩氛围",
    "note": "把爆炸后的灰烬拍得很安静，比较它和冷色方案的情绪。",
    "medium": "灰粉夕照",
    "engine": "kling4",
    "label": "Kling Image 4.0",
    "model": "kling/kling-image-4.0/text-to-image",
    "output": "canvas_media/PH_art03_Q4_灰落如金_色彩氛围.png",
    "cost_usd": "0.063",
    "size": [
      2720,
      1536
    ],
    "upstream": "Kling AI"
  }
];
