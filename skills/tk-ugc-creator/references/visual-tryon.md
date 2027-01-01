# 模块四（视觉穿搭 / 穿后收腰定妆图）：9:16 居家自然光单人上身实拍

本模块用于产出 **「达人穿上目标塑身衣 / 穿搭产品后的定妆图」**，命名规则为 `<handle>_03_tryon_<SKU>_<color>`（如 `rachel_midwestmess_03_tryon_K226602_black.png`），可直接被 Vidoom **一键智能导入** 自动识别并按 `(产品 SKU, 色号)` 挂载到对应人物板的「穿后收腰定妆图」槽位。

> **为什么需要单独出这张图**：
> - `01_headshot` 与 `02_sheet_details` 永远保持**素身日常便服、不穿产品**，用于通用建档与 `Before`（穿前原态）镜头；
> - `03_tryon_<SKU>_<color>` 专用于 `After` / 塑身衣展示 / 穿搭带货视频：喂给视频模型时**直接替代胖身三视图并省去重复产品平铺图**，避免模型一边想还原基础三视图的腰腹、一边又要压缩腰围而产生画面冲突。

## 参考图输入要求

- `<handle>_01_headshot`（锁定脸型、五官、真实毛孔、发缝与 A1/A2 面部防镜像特征）
- `<handle>_02_sheet_details`（锁定真实身高比例、手臂/肩膀/大腿自然轮廓与 A3–A5 左右配饰锚点）
- 目标 **产品 SKU 参考图**（锁定领口/肩带/腰头/裤长/前片结构/颜色与面料肌理）

## 五大铁律（违反任意一条必须重出）

1. **9:16 单人单画面，严禁 Before/After 分屏**：只能出现**同一位达人穿好产品后的一个完整画面**；绝不能把「穿前 + 穿后」拼在一张图里（视频模型会把分屏带进成片），绝不能做成纯白底多视角拼版。
2. **只收紧腰腹，严格保留大码原貌**：穿上塑身衣后，**仅腰腹、胃部与侧腰呈现真实平滑的压缩收紧曲线**；**必须保留**达人原本的脸型、下颌线、双下巴软肉（若有）、手臂肉感、肩膀宽度、胸背厚度与大腿自然围度——严禁把她修成瘦脸锥子网红或细腿超模，否则与 `Before` 判若两人。
3. **1:1 产品结构锁定**：严格还原所附产品图与 SKU 参数的领口/肩带、前片平滑无多余结构（无排扣的款式严禁脑补排扣/拉链）、腰头高度与平折收边、裤长包覆范围（如平角五分裤绝不能画成三角底裤）、颜色及哑光/缎面织物肌理。
4. **左右防镜像双坐标锚点**：严格沿用档案里的 `A1`–`A5` 解剖侧与画面侧（面部小痣、偏分方向、耳饰、左手腕手表/发圈、右手戒指等），禁止镜像反转。
5. **居家自然窗光原片直出（SOOC），零文字零影楼光**：贴合档案 `6.2` 的生活化居家场景（白天自然窗光、浅色墙面或卧室衣柜前、柔和自然阴影、手机后置原相机直出轻微噪点），全身或膝上取景、正面或轻 3/4 侧身自然站立；**画面零叠加文字、零标题、零水印、零 UI 标签**。

---

## 模板 4-A：中文实拍提示词（传 `01_headshot` + `02_sheet_details` + 产品图）

```text
严格参考上传的真人面部定妆照、16:9 人物身份板与目标塑身衣产品参考图，保持同一位欧美真人的长相、骨相、真实年龄皮肤纹理、发缝碎发、自然手臂与大腿围度及所有左右配饰位置完全一致，生成一张 9:16 竖屏、居家自然光单人穿后收腰实拍定妆照（Single-person candid post-wear try-on photo）。

画面构图与场景（严禁分屏与棚拍）：
- 仅单人单画面，全身或膝上竖构图，人物站在 [原样粘贴档案 6.2 生活化实拍场景预设，或改为简洁居家卧室/衣柜前自然光墙面] 前，正面自然放松站立或轻微 3/4 侧身转向镜头（双臂轻松垂放或一手自然轻扶侧腰上方不遮挡核心版型），清晰展示腰腹、胯部与腿部裤长线条。
- 严格禁止左右对比 / Before & After 分屏拼图，禁止纯白底多视图拼版，画面任意位置零文字、零标签、零水印、零边框。

身材真实度与定向塑形锁（核心）：
- [原样粘贴档案中的外貌锁定句，保留原本脸型、双下巴软肉、肩膀宽度、手臂与大腿自然肉感]。
- 仅腰腹核心区域呈现穿上该塑身衣后的真实平滑压缩收紧效果：小腹明显被托住压平、侧腰顺滑收窄、形成自然真实的收腰曲线；严禁过度 P 瘦成网红锥子脸、竹竿手臂或超模细腿。

产品 1:1 结构锁定：
- 穿着目标参考图中的 [SKU 编号 + 英文色号与中文色号，如 K226602 deep satin matte black 缎面黑] [产品精确款式描述，如：无袖一体式平角五分裤塑身连体衣，V 领细肩带、平滑前腹面板、细密针织侧腰分区、不透肉及大腿中段平角裤腿（绝非三角底裤、绝无前排扣或拉链）]。
- 保持面料真实哑光/缎面微光、自然贴肤张力褶皱与接缝走线，绝不擅自改款或凭空增加蕾丝网格。

左右防镜像配饰硬锁定：
- [仅列出穿该穿搭时仍保留的 A1–A5 锚点，并同时写明人物解剖侧与正面画面侧]。

摄影质感与自然光：
- 白天柔和自然窗光，手机后置原相机未精修直出质感（SOOC），保留真实毛孔、肤色不均、发际线碎发、微弱自然阴影与轻微手机传感器微粒；严禁影楼柔光箱油光、塑料磨皮、AI 美颜滤镜、3D 建模、CG 渲染、漫剧插画风；严禁多余人物、多余手指、裁切头顶或鞋脚以及任何画面文字与水印。
```

## 模板 4-B：English Photo Prompt（Nano Banana / Flux / Seedream 推荐）

```text
Create a single unretouched 9:16 vertical candid smartphone photograph (SOOC) of the EXACT SAME real Western woman from the attached headshot and 16:9 character identity board, now wearing the EXACT garment shown in the attached product reference photo.

Framing & Real Home Setting (STRICT SINGLE FRAME):
- Single person, single full-height or knee-up vertical frame only — standing naturally straight-on or in a gentle 3/4 turn facing the camera with relaxed arms slightly clear of the waist so the full garment silhouette and mid-thigh hem are clearly visible.
- Set in [paste English home everyday scene matching persona, e.g., a tidy sunlit home bedroom/hallway corner with soft natural window daylight, lightly textured neutral wall, baseboard, and wood floor — clean behind her, zero clutter].
- STRICTLY NO Before/After split screen, NO side-by-side comparison, NO white studio turnaround collage, NO overlay text, NO labels, NO watermarks.

Targeted Realistic Slimming Rule (CRITICAL):
- Preserve her exact natural face, jawline softness, skin tone, pores, faint freckles/lines, hair parting, wispy flyaways, shoulder width, natural plus-size upper arms, and natural fuller thighs from the reference photos.
- Show realistic compression shaping ONLY across the torso and midsection inside the shapewear: a visibly flatter, smoothed lower abdomen and gently cinched, smooth curved waistline — authentic everyday shapewear fit, NEVER making her face, arms, or legs artificially skinny or fashion-model thin.

Exact 1:1 Garment Structural Lock:
- Wearing the exact [SKU + English colorway, e.g., K226602 deep satin matte black] [exact garment spec, e.g., sleeveless one-piece mid-thigh boyshort compression bodysuit with V-neck thin straps, smooth front abdomen panel, fine-knit side-waist panels, and opaque mid-thigh shorts legs — strictly no brief/triangle cut, no front hooks or zippers].
- Authentic fabric sheen, natural compression tension creases, and true seam placement; zero hallucinated lace, mesh, extra straps, or changed cut.

Strict Anti-Mirror Accessory Lock:
- Keep exact anatomical and viewer-side left/right anchors from the profile: [list retained A1–A5 anchors with both anatomical side and viewer-side].

Photographic Realism:
- Soft natural daytime window light, authentic unretouched rear smartphone camera look (SOOC) with subtle sensor grain, natural shadows, real skin pores and fabric texture.
--no before and after split screen, collage, multi-view turnaround, studio lighting, softbox, seamless white backdrop, plastic skin, airbrushed, beauty filter, overly skinny arms, slimmed face, changed face, brief cut, triangle panties, front hooks, zipper, added lace, sheer mesh, illustration, 3D render, CGI, overlay text, caption, watermark, extra fingers, extra limbs, cropped head
```

## 5 项出图质检（合格后再导入 Vidoom）

1. **单画面无分屏**：确认是干净的 9:16 单人单画面，无 Before/After 拼接、无任何文字或水印。
2. **脸与手臂未“换人”**：对比 `01_headshot` 与 `02_sheet_details`，脸型、发缝、手臂肉感、大腿比例还是同一位达人，只是腰腹明显被塑身衣收紧压平。
3. **产品版型零漂移**：领口、肩带、腰头、前片（有无排扣）、裤长（平角五分 vs 三角）、颜色与面料光泽 1:1 对齐产品图。
4. **防镜像零穿帮**：A1–A5 面部特征与配饰仍在人物自身同一解剖侧。
5. **归档命名对齐 Vidoom 自动识别**：保存为 `<handle>_03_tryon_<SKU>_<color>.png`（如 `rachel_midwestmess_03_tryon_K226602_black.png`），拖进 Vidoom 人物板即可自动识别并挂到对应产品色号。
