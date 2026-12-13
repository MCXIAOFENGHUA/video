# 给我一场日出  ·  ChatGPT

> 听说你升级了？  
> 给我一场日出。

[![给我一场日出 · 影片海报](https://github.com/MCXIAOFENGHUA/video/releases/latest/download/Poster.jpg)](https://github.com/MCXIAOFENGHUA/video/releases/latest/download/Sunrise.mp4)

**[下载 MP4](https://github.com/MCXIAOFENGHUA/video/releases/latest/download/Sunrise.mp4)**　/　[历次成片](https://github.com/MCXIAOFENGHUA/video/releases)　/　[渲染任务](https://github.com/MCXIAOFENGHUA/video/actions/workflows/sunrise.yml)

一支由代码绘制、作曲的非官方 ChatGPT 概念短片。片中的对话是创作设定。没有使用实拍素材、库存影像或采样音乐。

**00:33.600** · 1920 × 1080 · 30 fps · H.264 / AAC 48 kHz stereo

| 时间 | 镜头 | 声音 |
|---|---|---|
| 00:00.0 | 一句提问，一次邀请 | 键击与四个音符 |
| 00:04.8 | 正弦波铺成一片海 | 分解和弦 |
| 00:09.6 | 脉冲穿过波峰 | 心跳，100 BPM |
| 00:14.4 | 轨道收拢，光线熄灭 | 留白 |
| 00:19.2 | 海面亮起，飞鸟掠过太阳 | D 大调主题展开 |
| 00:29.0 | 说出想法。一起做出来。 | 尾奏 |

## 重新渲染

在 Actions 里选择 **Sunrise · 给我一场日出 → Run workflow**。也可以提交 `film/` 下的变更来触发。仅修改 `studio/` 时请手动触发。工作流会在输出通过完整解码后上传构建产物，并将电影和海报发布到 Releases。

本地使用 Ubuntu 24.04，在仓库根目录执行：

```sh
sudo apt-get update
sudo apt-get install -y ffmpeg fonts-noto-cjk fonts-dejavu-core python3-pil python3-numpy
/usr/bin/python3 film/render.py
```

- [光标、波形、轨道动画](studio/light.py)
- [天空、层峦、水面和飞鸟](studio/sea.py)
- [合成器、节奏与空间效果](studio/score.py)
- [字幕、混音、海报和编码](studio/master.py)

输出位于 `out/`。主片采用 BT.709 色彩和 faststart 排布，适合手机播放。
