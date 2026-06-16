import request from '@/utils/request'

export function summarizeDocument(data) {
  return request({
    url: '/ai/summarize/',
    method: 'post',
    data
  })
}

export function getSummaries(params) {
  return request({
    url: '/ai/summaries/',
    method: 'get',
    params
  })
}

export function getSummary(id) {
  return request({
    url: `/ai/summaries/${id}/`,
    method: 'get'
  })
}

export function chatWithDocument(data) {
  return request({
    url: '/ai/chat/',
    method: 'post',
    data
  })
}

export function getChatSessions(documentId) {
  return request({
    url: '/ai/chat/sessions/',
    method: 'get',
    params: documentId ? { document_id: documentId } : {}
  })
}

export function getChatHistory(sessionId, documentId) {
  return request({
    url: `/ai/chat/${sessionId}/`,
    method: 'get',
    params: documentId ? { document_id: documentId } : {}
  })
}
