# 模块二（核心身份板）：16:9 真人实拍全身三视图 + 细节

本模块将「**三视图（正/侧/背）**」「**欧美 TK 高频生活姿态/机位研究**」「**防镜像配饰、面料与持品手细节**」以及「**口播微表情研究**」融合成一张**非对称杂志编排感的 16:9 真人实拍人物身份板（Editorial Real-Human Identity Board）**。

彻底告别呆板的蓝图网格、目录表格与机械 3D 展示：用**纯净纯白色大片留白**、**大小比例错落的非对称构图**、**绝对零重叠的呼吸间距**与**全图零注释文字**，把同一位真实欧美人的多视角实拍研究呈现为一张电影选角导演级的视觉身份板——既赏心悦目，又能让后续 AI 图像与视频模型直接引用、零文字污染地吃透这个真人的骨相、轮廓、穿搭、生活姿态、防镜像配饰与情绪幅度。

> **新版简化参考链（已移除独立全身照）**：直接上传定稿的 **`<handle>_01_headshot`** 作为唯一面部参考图，并原样粘贴档案中的 `[外貌锁定句]` + `[穿搭与左右防镜像锁定句]` 即可直接产出 16:9 全身三视图人物身份板（基础穿搭保持素身无产品，用于通用建档与 `Before` 镜头）。

## 核心编排设计哲学（真人实拍版，拒绝照搬动画概念设定）

1. **纯白底非对称呼吸感构图，零机械网格**：
   - 画布底色严格为干净的**纯白色背景（pure solid white `#FFFFFF`）**，无场景杂物、无道具堆砌、无边框分割线、无水印。
   - **绝对零重叠铁律**：每个视角与细节研究之间必须留出清晰干净的纯白呼吸间距；严禁人物互相遮挡、严禁裁切头部或面部、严禁隐藏或堆叠肢体、严禁把多个动作融合在同一个身体上。
2. **克制精简的 6–8 组高像素实拍单元（绝不塞 15 个糊脸小人）**：
   - **1 个大号主视觉锚点（Hero Full-Body，略偏画布左中或中偏左）**：占比最大、视觉重心最稳的正面自然放松全身实拍，清晰交代真实欧美体型、日常穿搭垂坠与正面左右防镜像配饰。
   - **2 个三视图必备全身视角（中号独立研究，位于主视觉周侧）**：
     - **纯侧面全身（统一面朝画面右侧）**：完整露出人物解剖学左侧面（侧颜轮廓、发量厚度、单侧耳饰/胸袋/左手腕配饰、裤型与鞋侧）。
     - **纯背面全身**：完整展示后脑发际线与头发层次、外套/上衣背部结构、裤子后袋与鞋跟（左右与正面自然反转）。
   - **2 个贴合人设与 TK 实拍的日常动态姿态研究（中小型独立研究，按人设精选 2 个即可，保持清晰不拥挤）**：
     - 从以下贴合 TK 带货与日常视频的真实姿态中选 2 个：**自然坐姿（casual sitting，极适配书桌/沙发口播）**、**随性微侧倚靠或轻松转身 3/4 视角（relaxed 3/4 turn / casual lean）**、**自然迈步行走（natural candid walk）**、**略高机位生活视角（slight high-angle casual view，贴合 TK 俯拍自拍镜头感）**。
   - **1 组真人微表情研究区（2–3 个清晰头肩实拍，大小错落、不裁脸）**：展示该达人 TK 口播高频的真实细微情绪变化（如自然开场浅笑、认真讲细节微敛神、轻微挑眉吐槽/小惊喜），真实肌肉联动、绝不做夸张漫剧颜艺。
   - **1 组关键细节与防镜像局部研究区（2–3 处独立实拍近景，取代动画风黑色剪影）**：
     - 左右防镜像核心配饰/特征微距（如左手腕手表+发圈、或单侧耳饰与小痣）；
     - 服装领口/口袋/面料自然织物纹理与穿着折痕近景；
     - TK 惯用持品手部自然舒展近景（真实欧美肤色、指节纹路、干净短指甲与该手固定戒指）。
3. **实拍自然光活人质感（零动画书感、零影楼风、零黑色剪影）**：
   - 每个独立研究单元都保持**自然白天散射日光下的真实手机/35mm 相机未精修原片质感（SOOC）**——真实毛孔、微瑕疵、碎发、衣物重力折痕、真实手脚皮肤纹理；绝不使用“动画工作室”“手绘艺术书”“黑色角色剪影”“影楼柔光箱”等把画风拉偏的词。
4. **全图零注释文字铁律（除服饰本身自然元素外，画面一律无字）**：
   - **彻底不加任何角色 ID 文字块、标题、姓名、句柄、手写标签、标注说明、编辑箭头、数字编号或水印**，保持整张纯白身份板极致纯净，直接喂给任意图像/视频模型也不会产生乱码字污染。

---

## 模式 A：16:9 非对称真人实拍人物身份板（默认推荐）

### A-1 中文实拍提示词模板（直接传面部定稿照 `<handle>_01_headshot` 作参考）

```text
严格参考上传的真人面部定妆照，保持同一位欧美真人的长相、骨相比例、真实年龄质感、皮肤毛孔与微瑕疵、发型发缝完全一致，结合下方真实体型与穿搭描述，生成一张 16:9 宽画幅的高级电影选角级真人实拍人物身份板（Editorial Real-Human Identity Board）。

画布底色与极简美学：
- 纯净的纯白色背景（pure solid white），无环境杂物、无道具家具、无水印、无网格线与边框分割线。
- 拒绝死板的机械网格、蓝图目录和重复呆板排列；采用优雅克制的非对称编辑排版，保留大片纯白留白、清晰的图像大小主次层级与有呼吸感的视觉平衡。
- 严格零重叠铁律：画布上所有全身研究、头肩微表情与局部细节之间必须完全分离并留有干净的纯白呼吸间距；绝无图像重叠、绝无裁切面部、绝无隐藏或堆叠肢体、绝无合并姿态。

主体非对称编排结构（所有人物与局部均严格为自然光真实摄影原片）：
1. 【大号主视觉锚点｜略偏画布左侧居中】：一个醒目大号的自然正面全身实拍，双脚自然放松平稳站立、双臂轻松垂放两侧不插兜不叉腰，完整呈现真实欧美身形、日常穿搭自然垂坠与正面左右防镜像配饰。
2. 【中号三视图核心补全｜错落排布于主视觉右侧与中右区】：
   - 纯侧面全身实拍（统一面朝画面右侧）：清晰完整呈现人物的解剖学左侧面（左脸侧颜轮廓、左耳与左耳配饰、发量厚度、单侧左胸/左手腕配饰、服装侧面垂坠与鞋型侧面）；
   - 纯背面全身实拍：左右与正面自然反转（人物左侧在画面左侧、右侧在画面右侧），清晰展示 [原样粘贴档案背面结构预设：后脑发际线与头发层次、衣领后片、衣服背部拼接缝与后摆、裤子后袋与鞋跟]。
3. 【2 个日常真实生活姿态研究｜略小于主视觉，错落留白独立排布】：
   - 姿态一：[如：自然松弛的日常坐姿（双腿自然摆放、双手放松可见腕表与戒指，贴合居家口播状态）]；
   - 姿态二：[如：略带 3/4 角度的随性回眸站姿或自然迈步行走瞬间（展示真实衣褶动态与日常镜头感）]。
4. 【真人微表情研究区｜右上或中上独立留白区，2 至 3 个清晰的头肩近景，不裁脸】：
   - 依次呈现 [自然亲切微露齿浅笑（牵动眼角细笑纹）]、[认真讲解痛点时的专注微敛神]、[坦诚吐槽时的极轻挑眉抿嘴]；严格真实影视演员级微表情，绝不做漫剧夸张大表情。
5. 【防镜像与带货细节实拍研究区｜右下或左下独立留白区，3 个干净局部近景】：
   - 防镜像核心配饰近景：自然光清晰实拍 [写出核心单侧配饰与解剖侧，如人物左手腕复古钢表与发圈 / 左耳双耳饰与左脸颊小痣]；
   - 服装面料与领口走线近景：真实呈现 [上装与外套领口、缝线、织物纹理与穿着折痕]；
   - TK 惯用持品手部近景：自然光实拍人物 [惯用持品手，如右手] 自然微张轻托姿态，展现真实欧美手部肤色、自然指节纹路、干净短指甲与该手固定配饰。

零注释文字硬约束：
- 除服饰本身可能自带的自然细节外，整张纯白背景与画面任意角落严禁出现任何叠加文字、标题、人物姓名、句柄、ID 信息块、注释说明、手写标签、编号、编辑箭头或水印。

人物身份与跨视角左右防镜像硬锁定：
- [原样粘贴档案中的外貌锁定句]；[原样粘贴档案中的穿搭与左右防镜像锁定句]。
- 每一处视角均严格遵守解剖学左右一致性：正面时人物左侧特征在画面右侧；纯侧面朝右时展示人物完整左侧面；背面时人物左侧在画面左侧。

摄影质感与自然光：
- 每个独立的实拍单元均保持一致的白天柔和自然散射光与真实生活原相机直出（SOOC）光学质感（自然皮肤毛孔、真实发丝碎发、衣物日常折痕、轻微自然相机传感器微粒），脚下仅留极淡柔和接地微影。
- 严格要求为 100% 真实欧美活人摄影拼版身份板，适用于后续真实图像与视频制作；严禁出现任何动画工作室手绘感、插画、艺术书厚涂、黑色剪影、漫剧、动漫、游戏角色、3D 建模、UE5、CG 渲染、影楼柔光箱硬光、塑料磨皮、美颜滤镜；严禁出现任何画面文字、标题、注释、标签、ID 文字块、箭头、编号或水印（除服饰本身自然元素外）。
```

### A-2 英文实拍身份板模板（Nano Banana / Flux / Midjourney 推荐｜传 `<handle>_01_headshot`）

```text
Create an editorial, cinematic 16:9 live-action real-human character identity board of the EXACT SAME real Western person from the attached headshot photograph, dressed in the everyday wardrobe and realistic body proportions specified below.

Background & Curated Editorial Composition:
- Clean, pure solid white background (#FFFFFF) with generous negative space. Zero environment clutter, zero props, zero watermarks, zero grid lines or dividing boxes.
- Do NOT create a rigid catalog grid, blueprint sheet, or repetitive uniform turnaround table. Design an asymmetrical, elegant, high-end film casting & creative-director photographic lookboard using deliberate visual hierarchy, varied image scales, and generous pure-white breathing room.
- STRICT NON-OVERLAP RULES: Never overlap any figures or close-ups. Every full-body view, portrait, and detail study must have clean pure-white separation and breathing space around it. No cropped faces, no hidden or tangled limbs, no stacked figures, no merged poses.

Asymmetric Photographic Layout (every single element is an authentic unretouched natural-light real-life photograph):
1. [Hero Full-Body Anchor — large, placed slightly off-center left]: A commanding natural straight-on full-body candid photograph of the real person standing comfortably with relaxed arms at sides (no hands in pockets, no hands on hips, no stiff 3D A-pose), clearly establishing realistic Western body proportions, lived-in wardrobe drape, and front-view left/right anti-mirror accessories.
2. [Essential Turnaround Studies — medium scale, cleanly spaced around the hero]:
   - Strict right-facing side profile full-body study clearly displaying her/his anatomical LEFT side (left facial profile, hair back volume, left ear/chest/wrist anchors, natural garment drape, shoe profile);
   - Clean back-view full-body study (anatomical left on viewer's left, right on viewer's right) clearly showing [back hair layers, back of collar, garment back seams, back pockets, heels].
3. [2 Natural Everyday Life Pose Studies — slightly smaller, cleanly separated with negative space]:
   - Pose 1: [e.g., relaxed casual seated pose showing natural everyday posture with hands and wrist/ring accessories clearly visible];
   - Pose 2: [e.g., candid 3/4 turn over-the-shoulder glance or relaxed mid-stride walking study showing real fabric movement].
4. [Subtle Real Micro-Expression Study Cluster — clean upper-right negative space, 2–3 uncropped head-and-shoulders studies]:
   - Genuine warm conversational slight smile (natural eye-corner crinkles), focused attentive listening/explaining look, and subtle dry amused eyebrow raise—authentic subtle real-human expressions, never exaggerated cartoon faces.
5. [Anti-Mirror & Everyday Detail Study Cluster — clean lower-right negative space, 3 separated macro photographic studies]:
   - Anti-mirror accessory & facial anchor close-up: crisp natural-light close-up of [specify exact asymmetric anchor & anatomical side];
   - Fabric & neckline texture close-up: authentic weave, stitching, and lived-in creases of [collar/pocket/fabric];
   - Dominant product-holding hand study: natural-light close-up of her/his dominant [right/left] hand in a relaxed open/holding position showing real skin texture, knuckle creases, clean natural short nails, and exact ring/wrist state.

Strict Zero Overlay Text Rule:
- ZERO added text anywhere on the pure white background or image corners: NO titles, NO character name, NO handle, NO ID block, NO annotations, NO captions, NO labels, NO handwritten notes, NO callout arrows, NO numbers, NO watermarks (only natural details inherent to the clothing itself, if any).

Strict Identity & Cross-View Anti-Mirror Lock:
- [Paste English Appearance & Anti-Mirror Outfit Lock verbatim].
- Maintain 100% anatomical identity consistency across every study: identical face, bone structure, hair parting, pores/freckles/moles, lived-in clothing, body proportions, and strict anatomical left/right accessories (front view: anatomical left on viewer's right; right-facing profile: shows anatomical left side; back view: anatomical left on viewer's left).

Real-Life Photographic Consistency:
- Every individual photograph on the board shares consistent soft natural daytime ambient light and unretouched straight-out-of-camera (SOOC) everyday smartphone/35mm camera realism—visible natural pores, wispy stray hairs, real fabric gravity creases, faint soft grounded contact shadows beneath shoes, subtle natural sensor grain.
- Production-ready pure-white real-human photographic identity board for downstream AI photo and video generation --no text, typography, title, name label, ID block, captions, annotations, handwritten notes, callout arrows, numbers, off-white background, cream background, beige background, animation studio, illustration, artbook drawing, black silhouettes, comic, manga, anime, 3D render, CGI, Unreal Engine, MetaHuman, video game concept sheet, photo studio softbox lighting, commercial lookbook retouching, plastic skin, airbrushed, beauty filter, overlapping figures, cropped faces, extra fingers, watermark, border
```

---

## 模式 B：高精度分拍版（若单张 16:9 出现小脸像素不足或细节微偏时使用）

如果工具在 16:9 整张身份板中导致某个小姿态或微表情脸部细节不够锐利，改用分拍再拼接：

### B-1 补拍纯侧面 / 纯背面 / 日常坐姿单图（2:3 竖构图，传面部定稿照与三视图主视角）

```text
严格参考上传的真人面部定妆照与三视图主视角，保持同一位欧美真人的长相、真实身高体型、皮肤毛孔、发型发缝、服装自然折痕与左右配饰位置完全一致：[外貌锁定句]；[穿搭与左右防镜像锁定句]。
在干净的纯白色背景前，拍摄同一真人自然白天散射光下的 [纯侧面（面朝画面右侧）/ 纯背面 / 自然松弛日常坐姿] 2:3 全身生活实拍原片，自然松弛状态（绝非僵硬 3D 姿态），脚下极淡自然接触影。
[若拍纯侧面补写]：面朝画面右侧，完整呈现人物的解剖学左侧面（左脸侧颜、左耳配饰、左手腕配饰、发量厚度、衣摆侧面与鞋侧）。
[若拍纯背面补写]：背对镜头，解剖学左侧在画面左侧、右侧在画面右侧，清晰呈现 [后脑发际线与头发层次、衣领后片、背部走线、裤子后袋与鞋跟]。
手机/35mm 相机自然光未精修直出质感，严禁影楼风、动画插画、3D 渲染、文字与水印。
```

### B-2 TK 带货关键细节与微表情 2×2 独立研究图（1:1 构图，传面部定稿照与三视图主视角）

```text
严格参考上传的真人面部定妆照与三视图主视角，在纯净的纯白色背景上生成 4 组完全分离、留白充足的同自然光实拍近景研究（无边框、无任何注释文字、不重叠）：
- 左上【防镜像配饰微距】：自然光清晰实拍人物 [A1/A2/A3 核心单侧防镜像特征与配饰，标明解剖侧]；
- 右上【服装面料与领口走线微距】：真实展现 [领口、口袋走线、织物纹理与穿着折痕]；
- 左下【TK 持品惯用手特写】：自然光近景实拍人物惯用持品手（[右手/左手]）自然舒展轻托姿态，真实皮肤纹理、指节与干净自然短指甲；
- 右下【TK 口播微表情】：自然光头肩近景实拍同一真人对着镜头聊日常时的温暖克制微露齿浅笑（眼角轻微自然笑纹，绝非夸张漫剧颜艺）。
真实未精修自然光原片质感，严禁影楼柔光箱、动画插画、3D 渲染、材质球、黑色剪影、塑料磨皮、文字或边框。
```

## 人物身份板 6 项出图质检

1. **纯白底零重叠与视觉分离**：底色为干净纯白（不发黄发灰），每个全身视角、生活姿态、微表情和局部细节之间都有干净的纯白呼吸空间，没有任何裁脸、叠人或肢体互穿。
2. **真活人摄影质感（零动画书/零影楼味）**：每一格都是自然光未精修欧美真人原片，没有混入动画手绘、黑色剪影、3D CG 或商业棚拍磨皮感。
3. **跨视角人脸与身形锁定**：主视觉、侧面、背面、生活姿态与微表情一眼就是同一个真实欧美人。
4. **跨视角左右防镜像零穿帮**：纯侧面（朝右）准确露出人物**左侧**配饰与面部锚点；背面左右与正面正确反转；局部细节特写与全身方向完全一致。
5. **全图零注释文字**：除服饰本身自然元素外，空白处和角落没有任何姓名、句柄、标签、注释、编号、箭头或水印。
6. **可直接服务下游视频生成**：清晰提供面部、轮廓、日常坐/转身姿态、真实手部与微表情参考，无废格。
