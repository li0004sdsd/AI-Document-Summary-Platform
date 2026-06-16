import request from '@/utils/request'

export function getDocuments(params) {
  return request({
    url: '/documents/',
    method: 'get',
    params
  })
}

export function getDocument(id) {
  return request({
    url: `/documents/${id}/`,
    method: 'get'
  })
}

export function uploadDocument(data) {
  return request({
    url: '/documents/',
    method: 'post',
    data,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

export function deleteDocument(id) {
  return request({
    url: `/documents/${id}/`,
    method: 'delete'
  })
}

export function searchDocuments(keyword) {
  return request({
    url: '/documents/search/',
    method: 'get',
    params: { keyword }
  })
}

export function reparseDocument(id) {
  return request({
    url: `/documents/${id}/reparse/`,
    method: 'post'
  })
}
