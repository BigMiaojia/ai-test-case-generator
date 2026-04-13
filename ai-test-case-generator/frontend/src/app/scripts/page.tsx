'use client'
import { useEffect, useState } from 'react'
import { useRouter, useSearchParams } from 'next/navigation'
import dynamic from 'next/dynamic'
import toast from 'react-hot-toast'
import StepNav from '@/components/StepNav'
import { getScripts, updateScripts, triggerExecution } from '@/lib/api'

const CodeMirror = dynamic(() => import('@uiw/react-codemirror'), { ssr: false })

export default function ScriptsPage() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const taskId = searchParams.get('task') || ''

  const [scripts, setScripts] = useState<Record<string, string>>({})
  const [selectedFile, setSelectedFile] = useState<string>('')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [executing, setExecuting] = useState(false)
  const [showConfirm, setShowConfirm] = useState(false)

  useEffect(() => {
    if (!taskId) return
    getScripts(taskId).then(data => {
      setScripts(data)
      setSelectedFile(Object.keys(data)[0] || '')
      setLoading(false)
    }).catch(() => { toast.error('加载脚本失败'); setLoading(false) })
  }, [taskId])

  const handleSave = async () => {
    setSaving(true)
    try { await updateScripts(taskId, scripts); toast.success('脚本已保存') }
    catch { toast.error('保存失败') }
    finally { setSaving(false) }
  }

  const handleExecute = async () => {
    setExecuting(true)
    setShowConfirm(false)
    try {
      await updateScripts(taskId, scripts)
      const { exec_id } = await triggerExecution(taskId)
      toast.success('执行已启动！')
      router.push(`/execute?task=${taskId}&exec=${exec_id}`)
    } catch (e: any) {
      toast.error(e.response?.data?.detail || '执行失败')
      setExecuting(false)
    }
  }

  const todoCount = Object.values(scripts).join('\n').split('# TODO').length - 1

  if (loading) return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', zIndex: 1, position: 'relative' }}>
      <StepNav current={4} />
      <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div style={{ color: 'var(--text-secondary)' }}>加载脚本中...</div>
      </div>
    </div>
  )

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', position: 'relative', zIndex: 1 }}>
      <StepNav current={4} />

      {/* Confirm modal */}
      {showConfirm && (
        <div style={{
          position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.7)', zIndex: 100,
          display: 'flex', alignItems: 'center', justifyContent: 'center',
        }}>
          <div style={{
            background: 'var(--bg-elevated)', border: '1px solid var(--border-bright)',
            borderRadius: 12, padding: 32, maxWidth: 440, width: '90%',
          }}>
            <div style={{ fontSize: 20, marginBottom: 12 }}>▶ 确认执行脚本</div>
            <p style={{ color: 'var(--text-secondary)', fontSize: 13, lineHeight: 1.7, marginBottom: 16 }}>
              即将执行 <strong style={{ color: 'var(--accent)' }}>{Object.keys(scripts).length}</strong> 个脚本文件。
              {todoCount > 0 && (
                <><br /><span style={{ color: 'var(--yellow)' }}>⚠ 仍有 {todoCount} 处 TODO 占位符，请确认已填写实际 URL 和选择器。</span></>
              )}
            </p>
            <div style={{ display: 'flex', gap: 12, justifyContent: 'flex-end' }}>
              <button className="btn-secondary" onClick={() => setShowConfirm(false)}>取消</button>
              <button className="btn-primary" onClick={handleExecute}>确认执行</button>
            </div>
          </div>
        </div>
      )}

      {/* Toolbar */}
      <div style={{
        padding: '14px 24px', borderBottom: '1px solid var(--border)',
        background: 'var(--bg-panel)', display: 'flex', alignItems: 'center', gap: 16,
      }}>
        <div style={{ flex: 1, display: 'flex', alignItems: 'center', gap: 12 }}>
          <span style={{ fontFamily: 'var(--font-mono)', fontSize: 13, color: 'var(--text-secondary)' }}>
            {Object.keys(scripts).length} 个脚本文件
          </span>
          {todoCount > 0 && (
            <span style={{
              fontSize: 11, color: 'var(--yellow)',
              background: 'rgba(255,182,39,0.1)', border: '1px solid rgba(255,182,39,0.2)',
              padding: '2px 8px', borderRadius: 4, fontFamily: 'var(--font-mono)',
            }}>
              ⚠ {todoCount} TODO
            </span>
          )}
        </div>
        <button className="btn-secondary" onClick={handleSave} disabled={saving} style={{ fontSize: 13 }}>
          {saving ? '保存中...' : '💾 保存'}
        </button>
        <button
          className="btn-primary"
          onClick={() => setShowConfirm(true)}
          disabled={executing}
          style={{ fontSize: 13 }}
        >
          {executing ? <><span className="animate-spin">⟳</span> 执行中...</> : '▶ 批准并执行'}
        </button>
      </div>

      {/* Main editor layout */}
      <div style={{ flex: 1, display: 'flex', overflow: 'hidden' }}>
        {/* File sidebar */}
        <div style={{
          width: 220, borderRight: '1px solid var(--border)',
          background: 'var(--bg-panel)', overflow: 'auto', flexShrink: 0,
          padding: '12px 0',
        }}>
          <div style={{ padding: '0 12px 8px', fontFamily: 'var(--font-mono)', fontSize: 10, color: 'var(--text-muted)', letterSpacing: '0.1em' }}>
            SCRIPTS
          </div>
          {Object.keys(scripts).map(filename => (
            <div
              key={filename}
              onClick={() => setSelectedFile(filename)}
              style={{
                padding: '8px 16px', cursor: 'pointer',
                background: selectedFile === filename ? 'rgba(0,212,170,0.1)' : 'transparent',
                borderLeft: `2px solid ${selectedFile === filename ? 'var(--accent)' : 'transparent'}`,
                transition: 'all 0.15s',
                fontSize: 12, fontFamily: 'var(--font-mono)',
                color: selectedFile === filename ? 'var(--accent)' : 'var(--text-secondary)',
                display: 'flex', alignItems: 'center', gap: 8,
              }}
              onMouseEnter={e => { if (selectedFile !== filename) (e.currentTarget.style.background = 'var(--bg-surface)') }}
              onMouseLeave={e => { if (selectedFile !== filename) (e.currentTarget.style.background = 'transparent') }}
            >
              <span style={{ fontSize: 10 }}>🐍</span>
              <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {filename}
              </span>
            </div>
          ))}
        </div>

        {/* Code editor */}
        <div style={{ flex: 1, overflow: 'auto', background: 'var(--bg-base)' }}>
          {selectedFile && scripts[selectedFile] !== undefined ? (
            <CodeMirror
              value={scripts[selectedFile]}
              onChange={val => setScripts(prev => ({ ...prev, [selectedFile]: val }))}
              theme="dark"
              extensions={[]}
              style={{
                fontFamily: 'var(--font-mono)',
                fontSize: '13px',
                minHeight: '100%',
              }}
              basicSetup={{
                lineNumbers: true,
                foldGutter: true,
                highlightActiveLineGutter: true,
                highlightActiveLine: true,
              }}
            />
          ) : (
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100%', color: 'var(--text-muted)' }}>
              选择左侧脚本文件查看
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
