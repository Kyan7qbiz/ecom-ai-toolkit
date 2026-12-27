# 模块一：面部真实生活实拍定妆（Headshot）

目标是产出该欧美达人的**面部定稿锚点照**——一张在真实居家自然窗光下、干净日常室内素墙前用手机后置 2x 焦段/普通 50–85mm 镜头平拍直出的 3:4 绝对正面、锁骨截止头肩照。既锁死真实欧美骨相、皮肤微瑕疵与面部防镜像特征，又彻底摆脱影楼感、商业棚拍柔光箱感与 AI 磨皮假人味。

## 核心规则（面部阶段隔离协议）

1. **只从档案提取面部信息**：只使用 `persona-blueprint.md` 的 `[面部锁定句]`、面部防镜像锚点（A1/A2）和肩颈领口，**绝对禁止出现**身高、体型、手腕手表、戒指、下装、鞋、包或手部描述（否则模型会把头肩照拉成半身或全身）。
2. **双坐标锁定面部防镜像特征**：凡单侧痣、疤、耳饰、偏分发缝，必须同时写明「人物解剖侧」与「正面画面侧」，例如：`人物左脸颊偏外下方（正面画面右侧）一颗小巧深褐色痣`。
3. **真实自然窗光，彻底告别影楼风**：人物站在自家靠近窗户的日常浅色乳胶漆/石膏墙前，柔和均匀的白天自然窗光从正前方轻轻照亮面部——没有影楼柔光箱反光点、没有环形补光灯瞳孔圈、没有商业无缝灰背景纸。
4. **绝对正面 + 放松中性神态**：保持面部端正不偏头、表情松弛自然（像真人在家对着固定支架手机平视镜头），确保后续参考图链不跑偏。

## 1-A 标准正面头肩生活实拍模板（中文，直接复制）

```text
真实欧美素人日常居家自然光头肩正面原片，[精确年龄]岁[具体欧美族裔/国籍][性别]真人在自家靠近窗户的素色墙前平视镜头实拍的未精修生活照片。
朝向与表情：绝对正面面对镜头，头部端正居中，不转头、不侧脸、不歪头、不仰头低头，双肩与画面严格平行，鼻尖、下巴和两眼中点位于画面中轴线上，两侧耳朵露出程度一致，双眼视线直视镜头，表情平静松弛自然（像日常随手对着镜头拍照的状态，嘴唇自然轻闭，无刻意摆拍）。
骨相与五官：[原样粘贴档案中的面部锁定句]。
面部左右防镜像锚点严格锁定：[明确写出 A1/A2 的人物解剖侧与正面画面侧位置，例如：人物左脸颊偏外下方（正面画面右侧）一颗小巧深褐痣，右脸颊无痣；头发呈 3:7 偏左发缝（正面画面偏右侧分缝）；人物左耳（正面画面右侧）戴一枚 12mm 哑光小金圈与上方极小金耳骨钉，右耳（正面画面左侧）仅一颗极小金豆钉]。
真实皮肤与活人质感：[真实肤色]，清晰可见自然毛孔、极轻微的肤色不均与[日晒斑/雀斑/眼下微阴影/年龄自然细纹]，保留真实人类面部极细微的自然不对称，[完全素颜 / 极淡日常妆]，发际线与耳际有少量自然碎发，绝无磨皮和美颜滤镜感。
肩颈实拍衣领：[仅写锁骨与肩头以上可见的日常衣领面料、颜色、自然穿着纹理，无复杂挂饰]。
构图与镜头：智能手机后置 2x 光学焦段（或普通 50–85mm 镜头）平视实拍直出（SOOC），无广角畸变、无假人像抠图虚化，头肩大特写只拍头部、颈部和双肩上缘，画面下沿严格截止在锁骨和肩头位置，头部居中占画面高度约三分之二，3:4 竖构图。
光线与背景：白天正前方窗户透入的柔和自然日光均匀照亮面部（保留真实皮肤立体明暗与自然轻微眼下阴影，无任何影楼柔光箱或环形灯反光）；背景是真实欧美住宅室内普通的浅暖白/浅米灰哑光乳胶漆墙面（带极细微真实墙漆颗粒，自然轻微虚化，墙面干净无杂物、无画框、无商业无缝摄影背景纸）。
严格要求：完全像真实欧美普通人用原相机在家里拍出的未修图生活原片，带轻微自然手机传感器微粒；严禁出现影楼风、商业棚拍、时尚大片修图、插画、漫剧、动漫、游戏角色、3D 建模、CG 渲染、UE5、概念原画、塑料磨皮或网红滤镜；画面中不要出现胸部以下的身体、手臂、手、腰部和下装；除服饰本身自然元素外，画面严禁出现任何注释文字、标题、标签、水印或边框；画面中只有一个人。
```

## 1-B 英文实拍模板（Nano Banana / Flux / Midjourney 推荐）

```text
authentic unretouched straight-out-of-camera (SOOC) everyday natural-light portrait photograph of a real [age]-year-old [specific Western ethnicity & nationality] [man/woman] standing at home near a window facing the camera directly, strictly straight-on frontal view, head level and centered, zero head turn, zero head tilt, shoulders square and horizontal, both ears equally visible, nose tip and chin aligned on the vertical center line, eyes looking straight into the lens, calm relaxed everyday neutral expression with mouth gently closed.
[Paste English Face Lock Prompt verbatim].
Strict anti-mirror facial anchors: [explicitly state both anatomical side and viewer side in front view].
Authentic real-life human skin texture: clearly visible natural pores, subtle natural skin tone variation, [light sun freckles / fine eye-corner lines / faint natural under-eye crease / natural lip texture], subtle realistic human facial micro-asymmetry, natural wispy baby hairs along hairline and temples, [bare-faced / minimal everyday makeup], zero beauty filter, zero airbrushing, zero magazine gloss.
Wardrobe at neckline ONLY: [everyday collar/neckline fabric, color, natural lived-in texture visible strictly at collarbone and top of shoulders].
Camera & framing: shot straight-out-of-camera on an everyday smartphone 2x rear optical lens (~50-85mm equivalent, zero wide-angle distortion, no fake portrait-mode cutout blur), tight head-and-shoulders framing cropped strictly at the collarbone and top edge of the shoulders, head centered occupying roughly two-thirds of frame height, vertical 3:4 aspect ratio.
Natural home lighting & background: soft even natural daylight coming from a front-facing home window illuminating the face gently with honest real-world shadows (NO studio softboxes, NO ring-light catchlights); clean plain matte off-white/warm-gray painted interior apartment wall behind the head with subtle real paint texture and natural gentle optical falloff (NO photo studio seamless backdrop, NO concrete studio wall, no wall art or clutter).
Authentic casual everyday smartphone photo realism with subtle natural sensor grain, zero overlay text or annotations anywhere on the image (only natural details inherent to clothing if any), single real person only --no overlay text, annotations, captions, labels, title text, photo studio lighting, softbox, ring light, commercial headshot, glamour retouching, illustration, comic, manga, anime, 3D render, CGI, Unreal Engine, MetaHuman, video game character, concept art, digital painting, plastic skin, airbrushed, poreless, beauty filter, torso below collarbone, chest, arms, hands, waist, 3/4 view, turned head, head tilt, watermark, border
```

## 1-C 选角探索变体（2×2 四位真实欧美素人候选）

```text
为同一欧美 TikTok 生活达人人设生成 4 位不同真实欧美普通人的居家自然窗光正面头肩原片，排成 2×2 无边框网格。统一条件：[年龄段]、[欧美地域背景]、绝对正面直视镜头、放松自然中性表情、手机后置 2x 原相机直出质感、画面下沿截止在锁骨、自家靠窗浅色普通墙面背景、自然柔和窗光，全部保留真实毛孔、微瑕疵与碎发，零磨皮零影楼感。
4 位候选人差异：左上 [骨相脸型 + 发色发型 + 微特征]；右上 [骨相脸型 + 发色发型 + 微特征]；左下 [骨相脸型 + 发色发型 + 微特征]；右下 [骨相脸型 + 发色发型 + 微特征]。
要求：4 张生活照等大对齐，只拍到肩头以上，无任何数字、字母、文字或粗框，严禁影楼棚拍、漫剧、游戏 CG 或网红美颜脸。
```

## 面部实拍 5 项出图质检

1. **零影楼感 / 活人感过关**：光线自然像居家窗光原相机，有真实皮肤毛孔与自然发丝，完全不像商业摄影棚、游戏建模或 AI 磨皮脸。
2. **绝对正脸不偏头**：双耳可见度一致、双肩水平、双眼直视镜头。
3. **锁骨精准截止**：没有漏拍成半身/全身，也没有出现手臂或手。
4. **防镜像锚点落位准确**：A1/A2 在正面画面中的左右位置与档案表 100% 吻合。
5. **观众缘与真实素人感**：刷到像真实住在当地的普通欧美人，没有高冷精修感。
