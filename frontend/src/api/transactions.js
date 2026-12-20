import request from './request'

export function getTransactionList(params) {
  return request({ url: '/transactions/', method: 'get', params })
}

export function getTransaction(id) {
  return request({ url: `/transactions/${id}/`, method: 'get' })
}

export function createTransaction(data) {
  return request({ url: '/transactions/', method: 'post', data })
}

export function updateTransaction(id, data) {
  return request({ url: `/transactions/${id}/`, method: 'put', data })
}

export function deleteTransaction(id) {
  return request({ url: `/transactions/${id}/`, method: 'delete' })
}

export function getTransactionAttachments(id) {
  return request({ url: `/transactions/${id}/attachments/`, method: 'get' })
}

export function uploadAttachment(id, formData) {
  return request({
    url: `/transactions/${id}/attachments/`,
    method: 'post',
    data: formData,
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}
