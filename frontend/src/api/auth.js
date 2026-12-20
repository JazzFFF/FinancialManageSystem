import request from './request'

export function login(data) {
  return request({ url: '/users/login/', method: 'post', data })
}

export function register(data) {
  return request({ url: '/users/register/', method: 'post', data })
}

export function logout() {
  return request({ url: '/users/logout/', method: 'post' })
}

export function getMe() {
  return request({ url: '/users/me/', method: 'get' })
}

export function updateProfile(data) {
  return request({ url: '/users/me/', method: 'put', data })
}

export function changePassword(data) {
  return request({ url: '/users/change-password/', method: 'post', data })
}

export function getUserList(params) {
  return request({ url: '/users/', method: 'get', params })
}
