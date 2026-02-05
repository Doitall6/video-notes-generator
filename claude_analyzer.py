#!/usr/bin/env python3
"""
Claude API 集成模块
用于视频内容分析和笔记生成
"""

import os
import json
import requests

class ClaudeAnalyzer:
    """Claude API 分析器"""
    
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY", "")
        self.api_url = "http://212.64.83.115:3333/v1/chat/completions"  # 使用你的 API
        self.model = "claude-sonnet-4-5"
        
    def analyze_video_content(self, video_info, subtitles=None):
        """分析视频内容并生成笔记"""
        
        # 构建提示词
        prompt = self._build_prompt(video_info, subtitles)
        
        # 调用 API
        try:
            response = self._call_api(prompt)
            return response
        except Exception as e:
            print(f"⚠️ API 调用失败: {e}")
            return self._generate_fallback_notes(video_info)
    
    def _build_prompt(self, video_info, subtitles):
        """构建分析提示词"""
        
        # 格式化章节信息
        chapters_text = self._format_chapters(video_info.get('chapters', []))
        
        # 格式化字幕
        subtitle_text = subtitles[:5000] if subtitles else "（无字幕内容）"
        
        prompt = f"""请根据以下视频信息生成一份详细的结构化笔记。

# 视频信息

**标题：** {video_info['title']}
**UP主：** {video_info['uploader']}
**时长：** {video_info['duration']} 秒
**简介：** {video_info['description'][:500]}

# 章节信息

{chapters_text}

# 字幕内容

{subtitle_text}

---

请生成包含以下部分的笔记（使用 Markdown 格式）：

## 1. 内容摘要
用 3-5 句话概括视频的核心内容。

## 2. 详细笔记
按照章节或时间段组织，包含：
- 每个章节的主要内容
- 关键信息和数据
- 重要的操作步骤
- 技术要点

格式示例：
### 00:00 - 章节标题
- 要点1
- 要点2

## 3. 关键要点
提取 5-10 个最重要的要点，列表形式。

## 4. 技术细节
如果有技术内容，详细说明：
- 使用的工具/技术
- 配置方法
- 注意事项

## 5. 总结
总结视频的价值和适用场景。

---

请直接输出 Markdown 格式的笔记内容，不要包含其他说明。
"""
        return prompt
    
    def _format_chapters(self, chapters):
        """格式化章节信息"""
        if not chapters:
            return "（无章节信息）"
        
        result = []
        for chapter in chapters:
            start_time = chapter.get('start_time', 0)
            title = chapter.get('title', '')
            minutes = int(start_time // 60)
            seconds = int(start_time % 60)
            result.append(f"- {minutes:02d}:{seconds:02d} - {title}")
        
        return "\n".join(result)
    
    def _call_api(self, prompt):
        """调用 Claude API"""
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        data = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_tokens": 4000,
            "temperature": 0.7
        }
        
        print("🤖 正在调用 Claude API 分析视频...")
        
        response = requests.post(
            self.api_url,
            headers=headers,
            json=data,
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            content = result['choices'][0]['message']['content']
            print("✅ AI 分析完成！")
            return content
        else:
            raise Exception(f"API 返回错误: {response.status_code} - {response.text}")
    
    def _generate_fallback_notes(self, video_info):
        """生成备用笔记（当 API 失败时）"""
        
        chapters = video_info.get('chapters', [])
        chapters_text = ""
        
        if chapters:
            chapters_text = "\n## 详细笔记\n\n"
            for chapter in chapters:
                start_time = chapter.get('start_time', 0)
                title = chapter.get('title', '')
                minutes = int(start_time // 60)
                seconds = int(start_time % 60)
                chapters_text += f"### {minutes:02d}:{seconds:02d} - {title}\n\n（待补充详细内容）\n\n"
        
        notes = f"""
## 内容摘要

{video_info['description'][:300]}

{chapters_text}

## 关键要点

1. 视频时长：{int(video_info['duration'])} 秒
2. UP主：{video_info['uploader']}
3. （更多要点待 AI 分析补充）

## 总结

本视频由 {video_info['uploader']} 制作，时长 {int(video_info['duration']//60)} 分钟。

*注：本笔记为自动生成的基础版本，建议观看视频获取完整信息。*
"""
        return notes

if __name__ == "__main__":
    # 测试
    analyzer = ClaudeAnalyzer()
    
    test_video_info = {
        "title": "测试视频",
        "uploader": "测试UP主",
        "duration": 600,
        "description": "这是一个测试视频",
        "chapters": [
            {"start_time": 0, "title": "开场"},
            {"start_time": 120, "title": "主要内容"},
            {"start_time": 480, "title": "总结"}
        ]
    }
    
    result = analyzer.analyze_video_content(test_video_info)
    print(result)
