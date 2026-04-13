'use client'
import { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { useRouter } from 'next/navigation'
import toast from 'react-hot-toast'
import StepNav from '@/components/StepNav'
import { uploadFiles } from '@/lib/api'

function DropZone({
  label, hint, accept, files, onFiles
}: {
  label: string, hint: string, accept: Record<string, string[]>,
  files: File[], onFiles: (f: File[]) => void
}) {
  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    accept, onDrop: onFiles, multiple: true,
  })

  return (
    <div
      {...getRootProps()}
      style={{
        border: `1px dashed ${isDragActive ? 'var(--accent)' : 'var(--border-bright)'}`,
        borderRadius: 10,
        padding: '28px 24px',
        cursor: 'pointer',
        background: isDragActive ? 'rgba(0,212,170,0.04)' : 'var(--bg-surface)',
        transition: 'all 0.2s',
        minHeight: 140,
      }}
    >
      <input {...getInputProps()} />
      <div style={{ textAlign: 'center', pointerEvents: 'none' }}>
        <div style={{
          width: 44, height: 44, borderRadius: 10,
          background: 'var(--bg-elevated)', border: '1px solid var(--border-bright)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          margin: '0 auto 12px', fontSize: 20,
        }}>
          {isDragActive ? '⬇' : label === 'PRD 文档' ? '📄' : '🖼'}
        </div>
        <div style={{ fontWeight: 600, marginBottom: 4, color: 'var(--text-primary)' }}>{label}</div>
        <div style={{ fontSize: 12, color: 'var(--text-muted)' }}>{hint}</div>
        {files.length > 0 && (
          <div style={{ marginTop: 12, display: 'flex', flexWrap: 'wrap', gap: 6, justifyContent: 'center' }}>
            {files.map((f, i) => (
              <span key={i} style={{
                background: 'var(--bg-elevated)', border: '1px solid var(--border-bright)',
                borderRadius: 4, padding: '2px 10px',
                fontFamily: 'var(--font-mono)', fontSize: 11, color: 'var(--accent)',
              }}>{f.name}</span>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

function AnalysisBadge({ label, active }: { label: string, active: boolean }) {
  return (
    <div style={{
      display: 'flex', alignItems: 'center', gap: 8, padding: '10px 16px',
      background: active ? 'rgba(0,212,170,0.08)' : 'var(--bg-surface)',
      border: `1px solid ${active ? 'rgba(0,212,170,0.3)' : 'var(--border)'}`,
      borderRadius: 8, transition: 'all 0.3s',
    }}>
      <div style={{
        width: 8, height: 8, borderRadius: '50%',
        background: active ? 'var(--accent)' : 'var(--text-muted)',
        boxShadow: active ? '0 0 8px var(--accent)' : 'none',
        transition: 'all 0.3s',
      }} />
      <span style={{ fontSize: 12, color: active ? 'var(--text-primary)' : 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
        {label}
      </span>
    </div>
  )
}

export default function HomePage() {
  const router = useRouter()
  const [prdFiles, setPrdFiles] = useState<File[]>([])
  const [uiFiles, setUiFiles] = useState<File[]>([])
  const [uploading, setUploading] = useState(false)
  const [taskId, setTaskId] = useState<string | null>(null)
  const [progress, setProgress] = useState(0)
  const [statusMsg, setStatusMsg] = useState('')
  const [phase, setPhase] = useState<'upload' | 'processing'>('upload')

  const handleUpload = async () => {
    if (prdFiles.length === 0) { toast.error('请至少上传一个 PRD 文档'); return }
    setUploading(true)
    try {
      const res = await uploadFiles(prdFiles, uiFiles)
      setTaskId(res.task_id)
      setPhase('processing')
      pollStatus(res.task_id)
    } catch (e: any) {
      toast.error(e.response?.data?.detail || '上传失败')
      setUploading(false)
    }
  }

  const pollStatus = (id: string) => {
    const interval = setInterval(async () => {
      try {
        const { getTaskStatus } = await import('@/lib/api')
        const status = await getTaskStatus(id)
        setProgress(status.progress)
        setStatusMsg(status.message)
        if (status.status === 'done') {
          clearInterval(interval)
          toast.success(`生成完成！共 ${status.case_count} 条用例`)
          setTimeout(() => router.push(`/cases?task=${id}`), 800)
        } else if (status.status === 'failed') {
          clearInterval(interval)
          toast.error(status.error || '生成失败')
          setPhase('upload')
          setUploading(false)
        }
      } catch { clearInterval(interval) }
    }, 1500)
  }

  const processingSteps = [
    { label: 'PRD 文档解析', active: progress >= 10 },
    { label: 'UI 截图分析', active: progress >= 40 },
    { label: '规则引擎生成', active: progress >= 60 },
    { label: 'AI 语义补充', active: progress >= 70 },
    { label: '脚本自动生成', active: progress >= 80 },
  ]

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', position: 'relative', zIndex: 1 }}>
      <StepNav current={phase === 'upload' ? 1 : 2} />

      <main style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '40px 24px' }}>
        {phase === 'upload' ? (
          <div style={{ width: '100%', maxWidth: 720, animation: 'fadeInUp 0.5s ease' }}>
            {/* Header */}
            <div style={{ textAlign: 'center', marginBottom: 40 }}>
              <div style={{
                display: 'inline-block', fontFamily: 'var(--font-mono)', fontSize: 11,
                color: 'var(--accent)', letterSpacing: '0.2em', textTransform: 'uppercase',
                marginBottom: 12, padding: '4px 12px',
                border: '1px solid rgba(0,212,170,0.2)', borderRadius: 20,
                background: 'rgba(0,212,170,0.05)',
              }}>
                AI POWERED · QA AUTOMATION
              </div>
              <h1 style={{
                fontFamily: 'var(--font-sans)', fontSize: 32, fontWeight: 600,
                color: 'var(--text-primary)', lineHeight: 1.2, marginBottom: 10,
              }}>
                上传文档，生成测试用例
              </h1>
              <p style={{ color: 'var(--text-secondary)', fontSize: 14, lineHeight: 1.6 }}>
                支持 Word / PDF / 截图 + UI 原型图，自动生成符合平台格式的 Excel 与 Playwright 脚本
              </p>
            </div>

            {/* Upload zones */}
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginBottom: 24 }}>
              <DropZone
                label="PRD 文档"
                hint="Word · PDF · 截图（必填）"
                accept={{ 'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'], 'application/pdf': ['.pdf'], 'image/*': ['.png', '.jpg', '.jpeg'] }}
                files={prdFiles}
                onFiles={setPrdFiles}
              />
              <DropZone
                label="UI 截图"
                hint="Figma 导出 · 截图（可选）"
                accept={{ 'image/*': ['.png', '.jpg', '.jpeg'] }}
                files={uiFiles}
                onFiles={setUiFiles}
              />
            </div>

            {/* Capabilities hint */}
            <div style={{
              display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 10, marginBottom: 28,
            }}>
              {[
                { icon: '⚙', label: '等价类 + 边界值', desc: '规则引擎保覆盖基线' },
                { icon: '◎', label: 'AI 语义理解', desc: 'GPT-4o 补充创意场景' },
                { icon: '▶', label: 'Playwright 脚本', desc: '审核后一键自动执行' },
              ].map(item => (
                <div key={item.label} style={{
                  padding: '14px 16px', background: 'var(--bg-surface)',
                  border: '1px solid var(--border)', borderRadius: 8,
                }}>
                  <div style={{ fontSize: 18, marginBottom: 6 }}>{item.icon}</div>
                  <div style={{ fontWeight: 500, fontSize: 13, marginBottom: 3 }}>{item.label}</div>
                  <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>{item.desc}</div>
                </div>
              ))}
            </div>

            <button
              className="btn-primary"
              style={{ width: '100%', justifyContent: 'center', fontSize: 15, padding: '14px' }}
              onClick={handleUpload}
              disabled={uploading || prdFiles.length === 0}
            >
              {uploading ? (
                <><span className="animate-spin">⟳</span> 上传中...</>
              ) : (
                <>开始 AI 分析 →</>
              )}
            </button>
          </div>
        ) : (
          /* Processing phase */
          <div style={{ width: '100%', maxWidth: 560, animation: 'fadeInUp 0.4s ease' }}>
            <div style={{
              padding: 36, background: 'var(--bg-panel)',
              border: '1px solid var(--border)', borderRadius: 12,
            }}>
              {/* Animated scanner */}
              <div style={{
                position: 'relative', height: 4, background: 'var(--bg-elevated)',
                borderRadius: 2, marginBottom: 28, overflow: 'hidden',
              }}>
                <div style={{
                  height: '100%', width: `${progress}%`,
                  background: 'linear-gradient(90deg, var(--accent-dim), var(--accent))',
                  borderRadius: 2, transition: 'width 0.5s ease',
                  boxShadow: '0 0 12px var(--accent)',
                }} />
              </div>

              <div style={{ textAlign: 'center', marginBottom: 28 }}>
                <div style={{
                  width: 56, height: 56, borderRadius: '50%',
                  border: '2px solid var(--accent)', margin: '0 auto 16px',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  fontSize: 20, background: 'rgba(0,212,170,0.08)',
                  animation: 'pulse-accent 2s infinite',
                }}>◎</div>
                <div style={{ fontFamily: 'var(--font-mono)', fontSize: 22, fontWeight: 600, color: 'var(--accent)', marginBottom: 4 }}>
                  {progress}%
                </div>
                <div style={{ fontSize: 13, color: 'var(--text-secondary)' }}>{statusMsg || 'AI 正在分析中...'}</div>
                {taskId && (
                  <div style={{ marginTop: 6, fontFamily: 'var(--font-mono)', fontSize: 11, color: 'var(--text-muted)' }}>
                    TASK·{taskId.toUpperCase()}
                  </div>
                )}
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                {processingSteps.map(s => <AnalysisBadge key={s.label} {...s} />)}
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  )
}
