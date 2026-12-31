<h1 align="center">director</h1>

<p align="center">
  <strong>让你的 Agent 当导演，把一个想法拍成片子。</strong>
</p>

<p align="center">
  <img src="./repository-assets/repository-covers/director-cover.png" alt="director：从创意到完整视频的导演 Agent Skill" width="100%">
</p>

<p align="center">
  <a href="./SKILL.md"><img alt="Agent Skill" src="https://img.shields.io/badge/Agent-Skill-111111"></a>
  <a href="./LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-2EA44F"></a>
</p>

<p align="center">
  <a href="#3d-界面片">3D 界面片</a> ·
  <a href="#平面界面片">平面界面片</a> ·
  <a href="#动画解说">动画解说</a> ·
  <a href="#故事动画">故事动画</a> ·
  <a href="#剧情影像">剧情影像</a> ·
  <a href="#安装">安装</a>
</p>

`director` 是一个 Agent Skill，装进 Claude Code、Codex 这类 Agent 就能用。它教 Agent 拍五种片子：两种拍你的软件，三种讲故事。

每种都是从真实作品里总结出来的一整套做法，包括怎么写稿、怎么设计镜头、用什么工具、哪些坑要绕开。你负责想法和拍板，Agent 负责把它做出来。

| 你想做 | 用这种 | 画面怎么来 |
| --- | --- | --- |
| 把一个功能拍出质感 | [3D 界面片](#3d-界面片) | 真实截图，Blender 打光、运镜 |
| 产品发布、一口气讲很多功能 | [平面界面片](#平面界面片) | 真实录屏，代码逐帧合成 |
| 讲清一个概念或一段历史 | [动画解说](#动画解说) | AI 生成 |
| 讲自己或身边人的经历 | [故事动画](#故事动画) | AI 生成 |
| 把剧本拍成短剧、漫剧 | [剧情影像](#剧情影像) | AI 生成 |

## 3D 界面片

<img src="./repository-assets/examples/3d-ui-film.webp" alt="3D 界面片样片：一墙灰色的玻璃文件夹，镜头贴近其中一个，它变成蓝色，随后整面墙都有了颜色" width="100%">

把软件界面当成一件实物来拍。它有厚度，边缘会受光；层与层之间有影子和景深；一台真正的摄像机从全景一路走到特写。

界面不重画，形状和内容都来自真实的应用，所以片子的最后一帧可以正好落在真实窗口上。附带 Blender 工具：板材、玻璃、灯光、镜头曲线、弹簧动画。

> 使用 `director` 给我的应用拍一支 30 秒的 3D 界面片，只讲「文件夹封面」这一个功能。

[制作方法](./films/3d-ui-film/guide.md) · 需要 Blender，最好有独立显卡

## 平面界面片

<img src="./repository-assets/examples/flat-ui-film.webp" alt="平面界面片样片：彩色纸面上的真实应用窗口，镜头推近看打勾、画圈、换封面和深浅色切换" width="100%">

一张彩色纸面，一扇真实的窗口，一句很大的字。先看到完整的界面，再推近看清动作，切点踩在拍子上。

配乐和音效也由 Agent 用代码写出来，点击、打字、切镜都能对上，不用找素材，也没有版权问题。附带渲染器和合成器，49 秒的 2K 60 帧片子约 2 分钟渲完（M5 Pro）。

> 使用 `director` 给我的应用做一支 45 秒的发布片，用平面界面片，讲 10 个功能，配乐自己写。

[制作方法](./films/flat-ui-film/guide.md) · 需要 Node.js、Python、Chrome 和 ffmpeg

> 上面两支样片拍的是 [Quiet](https://github.com/s1dashu/quiet-md)，一款开源笔记应用。

## 动画解说

把抽象的概念变成具体的场景、人物和行动。适合解释理论、机制、人物思想和历史事件。内置 7 种画风。

https://github.com/user-attachments/assets/60e7e51f-8d3e-4004-a88d-f80f6f209d4d

<img src="./repository-assets/workflow-diagrams/animated-explainer-workflow.png" alt="动画解说制作流程：明确主题与受众、研究取舍与讲稿、关键人物参考图、逐片段视频 Prompt、确认片段 1 与音色、生成全部片段、交付剪辑" width="100%">

> 使用 `director` 做一支两分钟的动画解说，主题是「为什么人会拖延」。语气温柔，手绘风格，先和我确认讲稿。

[制作方法](./films/animated-explainer/guide.md) · 需要视频生成平台账号

## 故事动画

讲述者面对观众回看往事，也走进当时的场景重演一遍。适合亲身经历、身边人的故事，以及说明经过改编的第一人称作品。

<img src="./repository-assets/workflow-diagrams/storytime-animation-workflow.png" alt="故事动画制作流程：逐轮采集故事、隐私与改编边界、第一人称讲稿、讲述者形象设计、讲述层与重现层、逐片段视频 Prompt、确认片段 1 与音色、生成并交付剪辑" width="100%">

> 使用 `director` 把我这段经历做成故事动画。先和我一起理清细节、隐私边界和讲述者形象，再写稿。

[制作方法](./films/storytime-animation/guide.md) · 需要视频生成平台账号

## 剧情影像

人物、场景和声音前后一致，靠表演、对白和动作推动故事。适合把已经写好的剧本拍成短剧、漫剧或微电影。

https://github.com/user-attachments/assets/d7f23943-4fce-4c39-8815-3515fc354f87

<img src="./repository-assets/workflow-diagrams/cinematic-drama-workflow.png" alt="剧情影像制作流程：确认剧本与情节、拆分 15 秒片段、锁定视觉风格、人物卡与角色音色、场景与道具参考、片段素材矩阵、确认代表片段、生成并交付剪辑" width="100%">

> 使用 `director` 把我定稿的这场对决拍成漫剧。先建立人物、角色声音和场景参考，再拆分片段。

[制作方法](./films/cinematic-drama/guide.md) · 需要视频生成平台账号

<!-- 视觉风格章节暂时隐藏，风格预览调整完成后恢复
## 视觉风格

director 可以根据内容选择合适的视觉语言，也可以使用你提供的自定义风格描述。风格会贯穿人物造型、场景设计、材质、色彩、光影与运动方式，同时每一期的画面和镜头都会围绕具体内容重新创作。

以下是部分视觉效果：

<table>
  <tr>
    <td colspan="2" align="center" valign="top">
      <a href="./repository-assets/style-previews/cinematic-3d-animation-nietzsche-16x9-v3.webp"><img src="./repository-assets/style-previews/cinematic-3d-animation-nietzsche-16x9-v3.webp" alt="电影感 3D 动画效果图" height="220"></a><br>
      <b>电影感 3D 动画</b><br>
      <sub>手绘质感、克制色彩与富有叙事感的电影光影</sub><br>
      <a href="./films/animated-explainer/styles/cinematic-3d-animation.md">查看风格详情</a>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <a href="./repository-assets/style-previews/melancholic-blue-simple-line-animation.webp"><img src="./repository-assets/style-previews/melancholic-blue-simple-line-animation.webp" alt="忧郁蓝调简笔画效果图" height="220"></a><br>
      <b>忧郁蓝调简笔画</b><br>
      <sub>冷灰蓝纸面、笨拙铅笔线与安静内省的情绪</sub><br>
      <a href="./films/animated-explainer/styles/melancholic-blue-simple-line-animation.md">查看风格详情</a>
    </td>
    <td width="50%" align="center" valign="top">
      <a href="./repository-assets/style-previews/soft-colored-pencil-cute-animation.webp"><img src="./repository-assets/style-previews/soft-colored-pencil-cute-animation.webp" alt="柔和彩铅萌趣动画效果图" height="220"></a><br>
      <b>柔和彩铅萌趣动画</b><br>
      <sub>柔软轮廓、温暖纸纹与轻松亲切的可爱表达</sub><br>
      <a href="./films/animated-explainer/styles/soft-colored-pencil-cute-animation.md">查看风格详情</a>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <a href="./repository-assets/style-previews/clean-line-crayon-animation.webp"><img src="./repository-assets/style-previews/clean-line-crayon-animation.webp" alt="清爽线描蜡笔动画效果图" height="220"></a><br>
      <b>清爽线描蜡笔动画</b><br>
      <sub>明快色块、清楚线描与清爽有序的二维世界</sub><br>
      <a href="./films/animated-explainer/styles/clean-line-crayon-animation.md">查看风格详情</a>
    </td>
    <td width="50%" align="center" valign="top">
      <a href="./repository-assets/style-previews/dopamine-cute-3d-animation-16x9-v2.webp"><img src="./repository-assets/style-previews/dopamine-cute-3d-animation-16x9-v2.webp" alt="多巴胺萌趣 3D 动画效果图" height="220"></a><br>
      <b>多巴胺萌趣 3D 动画</b><br>
      <sub>Q 弹角色、明亮配色与充满活力的画面层次</sub><br>
      <a href="./films/animated-explainer/styles/dopamine-cute-3d-animation.md">查看风格详情</a>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center" valign="top">
      <a href="./repository-assets/style-previews/eastern-fantasy-male-lead.webp"><img src="./repository-assets/style-previews/eastern-fantasy-male-lead.webp" alt="东方奇幻 3D 动画电影男主人物效果图" width="49%"></a>
      <a href="./repository-assets/style-previews/eastern-fantasy-female-lead.webp"><img src="./repository-assets/style-previews/eastern-fantasy-female-lead.webp" alt="东方奇幻 3D 动画电影女主人物效果图" width="49%"></a><br>
      <b>东方奇幻 3D 动画电影</b><br>
      <sub>东方人物造型、华丽国漫材质与统一的半写实 3D 光影</sub><br>
      <a href="./films/cinematic-drama/styles/semi-realistic-3d-chinese-animation-film.md">查看风格详情</a>
    </td>
  </tr>
</table>

Storytime Animation 还提供[清爽白色圆身 Storytime 动画](./films/storytime-animation/styles/clean-white-character-storytime-animation.md)，用白色圆身二维人物、利落粗线和清楚的表演呈现轻松、亲近的个人故事。

你也可以直接描述自己想要的画面，例如"温暖的彩铅绘本""克制的黑白编辑插画"或"雨夜中的东方奇幻 3D 电影"。
-->

## 安装

直接告诉你的 Agent：

> 从 `https://github.com/s1dashu/director` 安装 `director` skill。

或者自己克隆到 skills 目录：

```sh
git clone https://github.com/s1dashu/director.git ~/.claude/skills/director   # Claude Code
git clone https://github.com/s1dashu/director.git ~/.codex/skills/director    # Codex
```

三种 AI 生成的片子通过 LibTV CLI 出片，也写好了即梦 CLI 的用法（还没有用它做完过整支作品），平台费用由你自己的账号承担。两种界面片的画面全部在自己的电脑上渲染；3D 界面片的配音和配乐可以用 LibTV 生成，旁白、音乐、画面一起上效果最好。

## 仓库怎么组织

```
SKILL.md      只负责选片子
films/        五种片子，每种一个文件夹
```

每个文件夹都是完整的：流程、指南、脚本、音色全在里面，不引用外面。改一种不会影响另一种，想只拿走一种，复制那个文件夹就行。

## 许可证

原创内容采用 [MIT License](./LICENSE)。第三方文档和外部链接内容遵循各自的许可条款。

<p align="center">
  <strong>用它拍出了片子，欢迎来 Issues 里给我们看。觉得有用，点个 Star。</strong>
</p>
