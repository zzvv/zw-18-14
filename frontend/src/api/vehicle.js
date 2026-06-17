import request from './request.js'

export function listVehicles(params) {
  return request.get('/vehicles', { params })
}

export function createVehicle(data) {
  return request.post('/vehicles', data)
}

export function updateVehicle(id, data) {
  return request.put(`/vehicles/${id}`, data)
}

export function deleteVehicle(id) {
  return request.delete(`/vehicles/${id}`)
}

export function uploadAttachment(vehicleId, fileType, file) {
  const formData = new FormData()
  formData.append('file', file)
  return request.post(`/vehicles/${vehicleId}/attachments`, formData, {
    params: { file_type: fileType },
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 60000,
  })
}

export function listAttachments(vehicleId) {
  return request.get(`/vehicles/${vehicleId}/attachments`)
}

export function deleteAttachment(vehicleId, attachmentId) {
  return request.delete(`/vehicles/${vehicleId}/attachments/${attachmentId}`)
}
