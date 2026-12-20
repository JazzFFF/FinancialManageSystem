import request from './request'

export function getAccountList(params) {
  return request({ url: '/accounts/', method: 'get', params })
}

export function getAccount(id) {
  return request({ url: `/accounts/${id}/`, method: 'get' })
}

export function createAccount(data) {
  return request({ url: '/accounts/', method: 'post', data })
}

export function updateAccount(id, data) {
  return request({ url: `/accounts/${id}/`, method: 'put', data })
}

export function deleteAccount(id) {
  return request({ url: `/accounts/${id}/`, method: 'delete' })
}

export function transfer(data) {
  return request({ url: '/transactions/transfer/', method: 'post', data })
}

export function getCategoryList(params) {
  return request({ url: '/categories/', method: 'get', params })
}

export function createCategory(data) {
  return request({ url: '/categories/', method: 'post', data })
}

export function updateCategory(id, data) {
  return request({ url: `/categories/${id}/`, method: 'put', data })
}

export function deleteCategory(id) {
  return request({ url: `/categories/${id}/`, method: 'delete' })
}

export function getTagList() {
  return request({ url: '/tags/', method: 'get' })
}

export function createTag(data) {
  return request({ url: '/tags/', method: 'post', data })
}
