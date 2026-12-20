import request from './request'

export function getDashboard() {
  return request({ url: '/reports/dashboard/', method: 'get' })
}

export function getMonthlySummary(params) {
  return request({ url: '/reports/monthly-summary/', method: 'get', params })
}

export function getYearlySummary(params) {
  return request({ url: '/reports/yearly-summary/', method: 'get', params })
}

export function getCategoryBreakdown(params) {
  return request({ url: '/reports/category-breakdown/', method: 'get', params })
}

export function getExportExcelUrl(params) {
  const qs = new URLSearchParams(params || {}).toString()
  return `/api/v1/reports/export/excel/${qs ? '?' + qs : ''}`
}

export function getExportPdfUrl(params) {
  const qs = new URLSearchParams(params || {}).toString()
  return `/api/v1/reports/export/pdf/${qs ? '?' + qs : ''}`
}
