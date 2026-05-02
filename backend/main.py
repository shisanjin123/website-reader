from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, HttpUrl
import httpx
from bs4 import BeautifulSoup
from openai import AsyncOpenAI
import os
import json
import asyncio
from typing import Optional
import re

app = FastAPI(title="网站解读器 API")

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:5174", "http://127.0.0.1:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# DeepSeek API 配置
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "sk-your-api-key-here")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")

client = AsyncOpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url=DEEPSEEK_BASE_URL
)


class AnalyzeRequest(BaseModel):
    url: str


class WebsiteContent(BaseModel):
    url: str
    title: str
    meta_description: Optional[str]
    headings: list[str]
    paragraphs: list[str]
    links: list[str]
    images: list[str]
    scripts: list[str]
    styles: list[str]
    raw_text: str


def validate_url(url: str) -> str:
    """验证并规范化 URL"""
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    # 简单验证 URL 格式
    if not re.match(r'https?://[^\s/$.?#].[^\s]*', url):
        raise ValueError("无效的 URL 格式")
    return url


async def fetch_website(url: str) -> WebsiteContent:
    """抓取网站内容"""
    try:
        async with httpx.AsyncClient(
            follow_redirects=True,
            timeout=30.0,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
        ) as client:
            response = await client.get(url)
            response.raise_for_status()
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="网站请求超时，请检查 URL 是否正确")
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code, detail=f"网站返回错误状态码: {e.response.status_code}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"无法访问该网站: {str(e)}")

    html = response.text
    soup = BeautifulSoup(html, "html.parser")

    # 提取标题
    title = soup.title.string if soup.title else "无标题"

    # 提取 meta description
    meta_desc_tag = soup.find("meta", attrs={"name": "description"})
    meta_description = meta_desc_tag.get("content") if meta_desc_tag else None

    # 提取标题层级
    headings = []
    for tag in ["h1", "h2", "h3"]:
        for heading in soup.find_all(tag):
            text = heading.get_text(strip=True)
            if text:
                headings.append(f"[{tag.upper()}] {text}")

    # 提取段落
    paragraphs = []
    for p in soup.find_all("p"):
        text = p.get_text(strip=True)
        if text and len(text) > 10:
            paragraphs.append(text)

    # 提取链接
    links = []
    for a in soup.find_all("a", href=True):
        href = a.get("href", "")
        if href.startswith(("http://", "https://")):
            links.append(href)

    # 提取图片
    images = []
    for img in soup.find_all("img", src=True):
        images.append(img.get("src", ""))

    # 提取脚本和样式
    scripts = [s.get("src", "") for s in soup.find_all("script", src=True)]
    styles = [l.get("href", "") for l in soup.find_all("link", rel="stylesheet")]

    # 提取纯文本
    for script in soup(["script", "style"]):
        script.decompose()
    raw_text = soup.get_text(separator="\n", strip=True)

    return WebsiteContent(
        url=url,
        title=title,
        meta_description=meta_description,
        headings=headings[:30],
        paragraphs=paragraphs[:20],
        links=links[:50],
        images=images[:20],
        scripts=scripts[:10],
        styles=styles[:10],
        raw_text=raw_text[:5000]
    )


def build_analysis_prompt(content: WebsiteContent) -> str:
    """构建 AI 分析提示词"""
    return f"""请对以下网站进行全面分析，输出结构化的解读报告。

## 网站基本信息
- URL: {content.url}
- 标题: {content.title}
- Meta 描述: {content.meta_description or '无'}

## 页面结构
### 标题层级
{chr(10).join(content.headings[:20]) if content.headings else '无标题结构'}

### 主要内容段落
{chr(10).join(content.paragraphs[:10]) if content.paragraphs else '无主要内容'}

### 技术特征
- 脚本文件: {', '.join(content.scripts[:5]) if content.scripts else '无外部脚本'}
- 样式文件: {', '.join(content.styles[:5]) if content.styles else '无外部样式'}

### 页面文本摘要
{content.raw_text[:2000]}

---

请从以下 6 个维度进行分析，每个维度用二级标题分隔：

## 1. 功能定位
分析这个网站的核心功能和定位是什么（如：电商平台、内容社区、企业官网、SaaS 工具等）。

## 2. 目标用户
推测这个网站的目标用户群体是谁（年龄、职业、需求等）。

## 3. 技术栈推测
根据页面特征推测使用的技术栈（前端框架、CMS、CDN 等）。

## 4. 内容结构
分析网站的内容组织方式和信息架构。

## 5. SEO 评估
评估网站的 SEO 优化程度（标题、描述、标题层级、链接结构等）。

## 6. 优缺点总结
总结网站的优点和可以改进的地方，给出具体建议。

请用中文回答，内容要专业、具体、有深度。"""


async def generate_analysis(content: WebsiteContent):
    """流式生成 AI 分析"""
    prompt = build_analysis_prompt(content)

    try:
        stream = await client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "你是一位资深的网站分析师和技术专家，擅长从多个维度分析网站的质量、定位和技术实现。"},
                {"role": "user", "content": prompt}
            ],
            stream=True,
            temperature=0.7,
            max_tokens=2000
        )

        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
    except Exception as e:
        yield f"\n\n[AI 分析出错: {str(e)}]"


@app.post("/api/analyze")
async def analyze_website(request: AnalyzeRequest):
    """分析网站 - SSE 流式返回"""
    # 验证 URL
    try:
        url = validate_url(request.url)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # 抓取网站内容
    content = await fetch_website(url)

    # SSE 流式返回
    async def event_stream():
        # 先发送网站基本信息
        info = {
            "type": "info",
            "data": {
                "url": content.url,
                "title": content.title,
                "meta_description": content.meta_description
            }
        }
        yield f"data: {json.dumps(info, ensure_ascii=False)}\n\n"

        # 发送分析开始信号
        yield f"data: {json.dumps({'type': 'start', 'data': '开始 AI 分析...'})}\n\n"

        # 流式输出 AI 分析
        async for text in generate_analysis(content):
            chunk = {"type": "content", "data": text}
            yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"

        # 发送完成信号
        yield f"data: {json.dumps({'type': 'end', 'data': '分析完成'})}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {"status": "ok", "message": "网站解读器 API 运行正常"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
