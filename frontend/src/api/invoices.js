import request from './request'

export function getInvoiceList(params) {
  return request({ url: '/invoices/', method: 'get', params })
}

export function getInvoice(id) {
  return request({ url: `/invoices/${id}/`, method: 'get' })
}

export function uploadInvoice(formData) {
  return request({
    url: '/invoices/',
    method: 'post',
    data: formData,
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function updateInvoice(id, data) {
  return request({ url: `/invoices/${id}/`, method: 'put', data })
}
