# director

一个 Agent Skill，装进 Claude Code、Codex 这类 Agent，就能让它给你的软件拍宣传片。你给想法、拍板，它写稿、截图、打光、运镜、配音、配乐、剪辑，交出成片。

```sh
npx skills add s1dashu/director -g
```

装好以后，它在 Agent 里叫 `video-director`。以前装过的话，它原来叫 `director`，先删掉旧的：`npx skills remove director -g`

## 3D 界面片

<img src="./repository-assets/examples/3d-ui-film-launch.webp" alt="3D 界面片样片：吉祥物在真实的应用窗口上跳来跳去，图片落上画板，文件夹换上封面，图片铺满图库" width="100%">

把软件界面当成一件实物来拍。它有厚度，边缘会受光，一台真正的摄像机从全景一路走到特写。界面不重画，形状和内容都来自真实的应用。

旁白、音乐、画面一起上，镜头跟着拍子走，还能让产品的吉祥物来带路。可以介绍整个产品，也可以只讲一个功能，比如给文件夹换封面：

<img src="./repository-assets/examples/3d-ui-film-covers.webp" alt="3D 界面片样片：一墙灰色的玻璃文件夹，镜头贴近其中一个，它有了颜色，随后整面墙都亮起来" width="100%">

> 使用 `video-director` 给我的应用拍一支 45 秒的 3D 界面片，配上旁白和音乐。

[制作方法](./films/3d-ui-film/guide.md) · 需要 Blender，最好有独立显卡；配音和配乐用 LibTV 效果最好

## 平面界面片

<img src="./repository-assets/examples/flat-ui-film-launch.webp" alt="平面界面片样片：彩色纸面上的真实应用窗口，镜头推近看打勾、画圈、换封面和深浅色切换" width="100%">

一张彩色纸面，一扇真实的窗口，一句很大的字，切点踩在拍子上。适合产品发布，一口气讲很多功能。配乐和音效由 Agent 用代码写出来，不用找素材。

> 使用 `video-director` 给我的应用做一支 45 秒的平面界面片，讲 10 个功能，配乐自己写。

[制作方法](./films/flat-ui-film/guide.md) · 需要 Node.js、Python、Chrome 和 ffmpeg

<sub>上面的样片拍的都是 [Quiet](https://github.com/s1dashu/quiet-md)，一款开源笔记应用。</sub>

## 也能讲故事

另外三种片子由 AI 生成画面，需要 LibTV 账号，费用由你自己的账号承担。

| [动画解说](./films/animated-explainer/guide.md) | [故事动画](./films/storytime-animation/guide.md) | [剧情影像](./films/cinematic-drama/guide.md) |
| :---: | :---: | :---: |
| <img src="./repository-assets/examples/animated-explainer.webp" alt="动画解说样片：讲尼采的 3D 动画" width="100%"> | <img src="./repository-assets/examples/storytime-animation.webp" alt="故事动画样片：金发的圆脸小人回忆自己的经历" width="100%"> | <img src="./repository-assets/examples/cinematic-drama.webp" alt="剧情影像样片：东方奇幻漫剧里的金龙与少年" width="100%"> |
| 讲清一个概念或一段历史 | 讲自己或身边人的经历 | 把剧本拍成短剧、漫剧 |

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

## 许可证

原创内容采用 [MIT License](./LICENSE)，第三方文档和外部链接内容遵循各自的许可条款。

用它拍出了片子，欢迎来 [Issues](https://github.com/s1dashu/director/issues) 里给我们看。
