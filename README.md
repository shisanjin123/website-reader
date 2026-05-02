# 网站解读器 Website Reader

一个基于 AI 的网站分析工具，输入任意网站 URL，自动从多个维度进行全面分析。

## 功能特性

- **功能定位分析** - 识别网站类型（电商、SaaS、企业官网等）
- **目标用户推测** - 分析目标用户群体特征
- **技术栈推测** - 识别前端框架、CMS、CDN 等技术
- **内容结构分析** - 评估信息架构和内容组织
- **SEO 评估** - 检查标题、描述、标题层级等 SEO 要素
- **优缺点总结** - 提供具体的改进建议

## 技术栈

**前端：**
- React 18 + TypeScript
- Vite 构建工具
- Ant Design UI 组件库

**后端：**
- Python FastAPI
- httpx + BeautifulSoup 网页抓取
- OpenAI SDK (DeepSeek API)
- SSE 流式传输

## 快速开始

### 前置要求

- Python 3.8+
- Node.js 16+
- DeepSeek API Key

### 配置

1. 复制环境变量配置文件：
```bash
cp backend/.env.example backend/.env
```

2. 编辑 `backend/.env`，填入你的 DeepSeek API Key：
```
DEEPSEEK_API_KEY=sk-your-api-key-here
DEEPSEEK_BASE_URL=https://api.deepseek.com
```

### 启动服务

**方式一：一键启动（推荐）**

Windows:
```bash
start.bat
```

Linux/Mac:
```bash
chmod +x start.sh
./start.sh
```

**方式二：分别启动**

启动后端：
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
python main.py
```

启动前端：
```bash
cd frontend
npm install
npm run dev
```

### 访问应用

- 前端界面: http://localhost:5173
- 后端 API: http://localhost:8000
- API 文档: http://localhost:8000/docs

## 项目结构

```
website-reader/
├── backend/              # Python 后端
│   ├── main.py          # FastAPI 主程序
│   ├── requirements.txt # Python 依赖
│   └── .env.example     # 环境变量示例
├── frontend/            # React 前端
│   ├── src/
│   │   ├── App.tsx      # 主组件
│   │   └── App.css      # 样式
│   └── package.json     # Node 依赖
├── start.sh             # Linux/Mac 启动脚本
├── start.bat            # Windows 启动脚本
└── README.md            # 项目文档
```

## API 接口

### POST /api/analyze

分析网站，返回 SSE 流。

**请求体：**
```json
{
  "url": "https://example.com"
}
```

**SSE 响应事件：**
- `info` - 网站基本信息
- `start` - 分析开始
- `content` - 分析内容（流式）
- `end` - 分析完成

## 许可证

MIT License
