import { useState, useRef } from 'react'
import {
  Input,
  Button,
  Card,
  Typography,
  Space,
  Spin,
  message,
  Steps,
  Tag,
  Alert
} from 'antd'
import {
  SearchOutlined,
  GlobalOutlined,
  LoadingOutlined,
  CheckCircleOutlined,
  RobotOutlined,
  LinkOutlined
} from '@ant-design/icons'
import './App.css'

const { Title, Paragraph, Text } = Typography

interface WebsiteInfo {
  url: string
  title: string
  meta_description: string | null
}

interface AnalysisState {
  loading: boolean
  currentStep: number
  websiteInfo: WebsiteInfo | null
  content: string
  error: string | null
}

function App() {
  const [url, setUrl] = useState('')
  const [state, setState] = useState<AnalysisState>({
    loading: false,
    currentStep: 0,
    websiteInfo: null,
    content: '',
    error: null
  })
  const contentRef = useRef<HTMLDivElement>(null)

  const handleAnalyze = async () => {
    if (!url.trim()) {
      message.warning('请输入网站 URL')
      return
    }

    setState({
      loading: true,
      currentStep: 0,
      websiteInfo: null,
      content: '',
      error: null
    })

    try {
      const response = await fetch('http://localhost:8000/api/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ url: url.trim() })
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || '请求失败')
      }

      const reader = response.body?.getReader()
      const decoder = new TextDecoder()

      if (!reader) {
        throw new Error('无法读取响应流')
      }

      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()

        if (done) {
          break
        }

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6))

              switch (data.type) {
                case 'info':
                  setState(prev => ({
                    ...prev,
                    currentStep: 1,
                    websiteInfo: data.data
                  }))
                  break

                case 'start':
                  setState(prev => ({
                    ...prev,
                    currentStep: 2
                  }))
                  break

                case 'content':
                  setState(prev => ({
                    ...prev,
                    content: prev.content + data.data
                  }))
                  // 自动滚动到底部
                  setTimeout(() => {
                    contentRef.current?.scrollTo({
                      top: contentRef.current.scrollHeight,
                      behavior: 'smooth'
                    })
                  }, 50)
                  break

                case 'end':
                  setState(prev => ({
                    ...prev,
                    currentStep: 3,
                    loading: false
                  }))
                  message.success('分析完成！')
                  break
              }
            } catch (e) {
              // 忽略解析错误
            }
          }
        }
      }
    } catch (error) {
      setState(prev => ({
        ...prev,
        loading: false,
        error: error instanceof Error ? error.message : '分析过程中发生错误'
      }))
      message.error('分析失败，请重试')
    }
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !state.loading) {
      handleAnalyze()
    }
  }

  const renderMarkdown = (text: string) => {
    // 简单的 Markdown 渲染
    return text.split('\n').map((line, index) => {
      // 标题
      if (line.startsWith('## ')) {
        return (
          <h3 key={index} style={{ marginTop: 16, marginBottom: 8, color: '#1890ff' }}>
            {line.slice(3)}
          </h3>
        )
      }
      if (line.startsWith('### ')) {
        return (
          <h4 key={index} style={{ marginTop: 12, marginBottom: 6, color: '#595959' }}>
            {line.slice(4)}
          </h4>
        )
      }
      // 列表项
      if (line.startsWith('- ') || line.startsWith('* ')) {
        return (
          <div key={index} style={{ paddingLeft: 16, marginBottom: 4 }}>
            • {line.slice(2)}
          </div>
        )
      }
      // 空行
      if (line.trim() === '') {
        return <br key={index} />
      }
      // 普通文本
      return <Paragraph key={index} style={{ marginBottom: 4 }}>{line}</Paragraph>
    })
  }

  const steps = [
    {
      title: '输入 URL',
      icon: <LinkOutlined />
    },
    {
      title: '抓取网站',
      icon: <GlobalOutlined />
    },
    {
      title: 'AI 分析',
      icon: <RobotOutlined />
    },
    {
      title: '完成',
      icon: <CheckCircleOutlined />
    }
  ]

  return (
    <div className="app-container">
      <div className="header">
        <Title level={2} style={{ marginBottom: 8 }}>
          <GlobalOutlined style={{ marginRight: 12 }} />
          网站解读器
        </Title>
        <Paragraph type="secondary">
          输入任意网站 URL，AI 将从功能定位、目标用户、技术栈、内容结构、SEO、优缺点等维度进行全面分析
        </Paragraph>
      </div>

      <Card className="input-card">
        <Space.Compact style={{ width: '100%' }}>
          <Input
            size="large"
            placeholder="请输入网站 URL，例如：https://github.com"
            prefix={<SearchOutlined />}
            value={url}
            onChange={e => setUrl(e.target.value)}
            onKeyPress={handleKeyPress}
            disabled={state.loading}
          />
          <Button
            type="primary"
            size="large"
            icon={state.loading ? <LoadingOutlined /> : <SearchOutlined />}
            onClick={handleAnalyze}
            loading={state.loading}
          >
            {state.loading ? '分析中...' : '开始分析'}
          </Button>
        </Space.Compact>
      </Card>

      {(state.currentStep > 0 || state.error) && (
        <Card className="progress-card" style={{ marginTop: 16 }}>
          <Steps
            current={state.currentStep}
            items={steps}
            size="small"
          />
        </Card>
      )}

      {state.websiteInfo && (
        <Card
          title={
            <Space>
              <GlobalOutlined />
              <span>网站信息</span>
            </Space>
          }
          style={{ marginTop: 16 }}
          size="small"
        >
          <Space direction="vertical" style={{ width: '100%' }}>
            <div>
              <Text strong>URL: </Text>
              <Tag color="blue">{state.websiteInfo.url}</Tag>
            </div>
            <div>
              <Text strong>标题: </Text>
              <Text>{state.websiteInfo.title}</Text>
            </div>
            {state.websiteInfo.meta_description && (
              <div>
                <Text strong>描述: </Text>
                <Text type="secondary">{state.websiteInfo.meta_description}</Text>
              </div>
            )}
          </Space>
        </Card>
      )}

      {state.error && (
        <Alert
          message="分析失败"
          description={state.error}
          type="error"
          showIcon
          style={{ marginTop: 16 }}
          closable
          onClose={() => setState(prev => ({ ...prev, error: null }))}
        />
      )}

      {state.content && (
        <Card
          title={
            <Space>
              <RobotOutlined />
              <span>AI 分析报告</span>
            </Space>
          }
          style={{ marginTop: 16 }}
          className="result-card"
        >
          <div className="content-container" ref={contentRef}>
            {renderMarkdown(state.content)}
            {state.loading && (
              <div style={{ textAlign: 'center', padding: '16px 0' }}>
                <Spin indicator={<LoadingOutlined style={{ fontSize: 24 }} spin />} />
                <Text type="secondary" style={{ display: 'block', marginTop: 8 }}>
                  正在生成分析报告...
                </Text>
              </div>
            )}
          </div>
        </Card>
      )}

      {!state.loading && !state.content && !state.error && (
        <Card className="placeholder-card" style={{ marginTop: 16 }}>
          <div className="placeholder-content">
            <RobotOutlined style={{ fontSize: 48, color: '#d9d9d9' }} />
            <Title level={4} type="secondary">等待分析</Title>
            <Paragraph type="secondary">
              输入网站 URL 并点击「开始分析」，AI 将为您生成详细的网站解读报告
            </Paragraph>
          </div>
        </Card>
      )}
    </div>
  )
}

export default App
