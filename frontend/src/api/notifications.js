import request from './request'

export function getNotificationList(params) {
  return request({ url: '/notifications/', method: 'get', params })
}

export function markNotificationRead(id) {
  return request({ url: `/notifications/${id}/read/`, method: 'post' })
}
