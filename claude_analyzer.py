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
        
    def analyze_video_content(self, video_info, subtitles=None, note_style="general"):
        """分析视频内容并生成笔记
        
        Args:
            video_info: 视频信息
            subtitles: 字幕内容
            note_style: 笔记风格
                - general: 通用笔记（默认）
                - reference: 资料整理类笔记
                - tutorial: 项目详细教程笔记
                - summary: 快速摘要笔记
                - technical: 技术深度笔记
        """
        
        # 构建提示词
        prompt = self._build_prompt(video_info, subtitles, note_style)
        
        # 调用 API
        try:
            response = self._call_api(prompt)
            return response
        except Exception as e:
            print(f"⚠️ API 调用失败: {e}")
            return self._generate_fallback_notes(video_info)
    
    def _build_prompt(self, video_info, subtitles, note_style="general"):
        """构建分析提示词"""
        
        # 格式化章节信息
        chapters_text = self._format_chapters(video_info.get('chapters', []))
        
        # 格式化字幕
        subtitle_text = subtitles[:5000] if subtitles else "（无字幕内容）"
        
        # 根据笔记风格选择模板
        style_templates = {
            "general": self._get_general_template(),
            "reference": self._get_reference_template(),
            "tutorial": self._get_tutorial_template(),
            "summary": self._get_summary_template(),
            "technical": self._get_technical_template()
        }
        
        template = style_templates.get(note_style, style_templates["general"])
        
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

{template}

---

请直接输出 Markdown 格式的笔记内容，不要包含其他说明。
"""
        return prompt
    
    def _get_general_template(self):
        """通用笔记模板"""
        return """请生成包含以下部分的笔记（使用 Markdown 格式）：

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
总结视频的价值和适用场景。"""
    
    def _get_reference_template(self):
        """资料整理类笔记模板"""
        return """请生成资料整理类笔记（使用 Markdown 格式）：

## 📚 资料概览
- **主题分类**：（如：技术教程/理论知识/工具介绍等）
- **难度等级**：（初级/中级/高级）
- **适用人群**：
- **前置知识**：

## 📋 核心内容整理

### 主要概念
列出视频中提到的所有重要概念、术语、定义

### 知识点清单
按主题分类整理：
- **主题1**
  - 知识点1
  - 知识点2
- **主题2**
  - 知识点1

### 资源链接
- 提到的工具/网站/文档链接
- 相关资料推荐

## 🔑 关键信息提取
- 重要数据/统计
- 关键结论
- 最佳实践

## 📝 学习笔记
- 需要深入学习的点
- 疑问和待解决问题
- 个人理解和总结

## 🎯 实践建议
- 如何应用这些知识
- 推荐的学习路径
- 后续学习资源"""
    
    def _get_tutorial_template(self):
        """项目详细教程笔记模板"""
        return """请生成项目详细教程笔记（使用 Markdown 格式）：

## 🎯 项目概述
- **项目名称**：
- **项目类型**：（Web应用/移动应用/工具/库等）
- **技术栈**：
- **难度等级**：
- **预计时间**：

## 📦 环境准备

### 系统要求
- 操作系统
- 软件版本要求

### 依赖安装
```bash
# 列出所有需要安装的依赖命令
```

### 项目初始化
```bash
# 项目创建和初始化步骤
```

## 🔨 详细实现步骤

### 步骤1：[步骤名称]
**目标**：
**操作**：
```code
# 代码示例
```
**说明**：
**注意事项**：

##
（重复上述格式）

## 📁 项目结构
```
project/
├── src/
├── config/
└── ...
```
说明每个目录/文件的作用

## 🔧 配置说明
- 配置文件位置
- 重要配置项说明
- 环境变量设置

## 🧪 测试运行
```bash
# 测试命令
```
预期结果：

## ⚠️ 常见问题
1. **问题1**
   - 原因：
   - 解决方案：

## 🚀 部署上线
- 部署步骤
- 注意事项

## 📚 扩展学习
- 进阶功能
- 优化建议
- 相关资源"""
    
    def _get_summary_template(self):
        """快速摘要笔记模板"""
        return """请生成快速摘要笔记（使用 Markdown 格式）：

## ⚡ 一句话总结
用一句话说明视频的核心内容

## 🎯 核心要点（3-5个）
1. 
2. 
3. 

## 💡 关键信息
- **主要观点**：
- **重要数据**：
- **实用技巧**：

## 🔗 相关资源
- 提到的工具/链接

## ✅ 行动建议
看完视频后可以立即采取的行动

📌 适用场景
这个视频适合什么情况下观看/应用"""
    
    def _get_technical_template(self):
        """技术深度笔记模板"""
        return """请生成技术深度笔记（使用 Markdown 格式）：

## 🔬 技术概览
- **技术领域**：
- **核心技术**：
- **应用场景**：

## 📐 架构设计

### 系统架构
- 整体架构图（文字描述）
- 各组件职责
- 数据流向

### 技术选型
- 使用的技术/框架
- 选型理由
- 优缺点分析

## 💻 核心实现

### 关键算法/逻辑
```
伪代码或详细说明
```

### 数据结构
- 使用的数据结构
- 设计考虑

### API设计
- 接口定义
- 参数说明
- 返回值

## ⚙️ 技术细节

### 性能优化
- 优化点
- 优化方法
- 效果对比

### 安全考虑
- 安全措施
- 潜在风险

### 错误处理
- 异常情况
- 处理策略

## 🧪 测试方案
- 测试策略
- 测试用例
- 边界条件

## 📊 性能指标
- 关键性能指标
- 基准测试结果

##层原理
- 实��细节
- 最佳实践

## 📚 技术参考
- 官方文档
- 相关论文
- 开源项目"""
    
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
