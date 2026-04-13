import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

export interface TaskStatus {
  task_id: string
  status: 'pending' | 'parsing' | 'generating' | 'done' | 'failed'
  progress: number
  message: string
  error?: string
  case_count: number
  script_count: number
}

export interface TestCase {
  id: string
  suite1: string
  suite2?: string
  suite3?: string
  title: string
  priority: 'P0' | 'P1' | 'P2' | 'P3'
  tags: string[]
  precondition?: string
  steps?: string
  expected?: string
  remark?: string
  warnings: string[]
}

export const uploadFiles = async (prdFiles: File[], uiFiles: File[]) => {
  const form = new FormData()
  prdFiles.forEach(f => form.append('prd_files', f))
  uiFiles.forEach(f => form.append('ui_files', f))
  const res = await api.post('/upload', form)
  return res.data as { task_id: string; message: string }
}

export const getTaskStatus = async (taskId: string): Promise<TaskStatus> => {
  const res = await api.get(`/task/${taskId}/status`)
  return res.data
}

export const getCases = async (taskId: string): Promise<TestCase[]> => {
  const res = await api.get(`/task/${taskId}/cases`)
  return res.data.cases
}

export const updateCases = async (taskId: string, cases: TestCase[]) => {
  const res = await api.put(`/task/${taskId}/cases`, cases)
  return res.data
}

export const exportExcel = (taskId: string) => {
  window.open(`/api/task/${taskId}/export`, '_blank')
}

export const getScripts = async (taskId: string): Promise<Record<string, string>> => {
  const res = await api.get(`/task/${taskId}/scripts`)
  return res.data.scripts
}

export const updateScripts = async (taskId: string, scripts: Record<string, string>) => {
  const res = await api.put(`/task/${taskId}/scripts`, scripts)
  return res.data
}

export const triggerExecution = async (taskId: string) => {
  const res = await api.post(`/task/${taskId}/execute`)
  return res.data as { exec_id: string }
}

export const getReports = async (taskId: string) => {
  const res = await api.get(`/task/${taskId}/reports`)
  return res.data.reports as any[]
}
