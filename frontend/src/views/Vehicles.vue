<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()" v-if="userStore.isAdmin || userStore.userInfo?.role === 'dispatcher'">新增车辆</el-button>
      <el-select v-model="filterStatus" placeholder="状态筛选" clearable style="width: 140px; margin-left: 12px;">
        <el-option label="可用" value="available" />
        <el-option label="出车中" value="on_duty" />
        <el-option label="维修中" value="in_repair" />
      </el-select>
    </div>
    <el-table :data="filteredList" size="small" border>
      <el-table-column prop="plate_no" label="车牌号" width="120" />
      <el-table-column prop="brand" label="品牌" width="100" />
      <el-table-column prop="model" label="型号" width="120" />
      <el-table-column prop="fuel_type" label="燃油类型" width="90" />
      <el-table-column prop="current_mileage" label="当前里程" width="100" />
      <el-table-column prop="status" label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)" size="small">{{ statusText(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="annual_inspection_date" label="年检日期" width="110">
        <template #default="{ row }">{{ fmtDate(row.annual_inspection_date) }}</template>
      </el-table-column>
      <el-table-column label="年检证" width="70" align="center">
        <template #default="{ row }">
          <el-icon v-if="hasAttachment(row, 'inspection_cert')" color="#67c23a" :size="16"><CircleCheckFilled /></el-icon>
          <el-icon v-else color="#dcdfe6" :size="16"><CircleCloseFilled /></el-icon>
        </template>
      </el-table-column>
      <el-table-column prop="insurance_date" label="保险日期" width="110">
        <template #default="{ row }">{{ fmtDate(row.insurance_date) }}</template>
      </el-table-column>
      <el-table-column label="保险单" width="70" align="center">
        <template #default="{ row }">
          <el-icon v-if="hasAttachment(row, 'insurance_policy')" color="#67c23a" :size="16"><CircleCheckFilled /></el-icon>
          <el-icon v-else color="#dcdfe6" :size="16"><CircleCloseFilled /></el-icon>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="140">
        <template #default="{ row }">
          <el-button size="small" text @click="openDialog(row)">编辑</el-button>
          <el-button size="small" text type="danger" @click="remove(row.id)">禁用</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑车辆' : '新增车辆'" width="620px" :close-on-click-modal="false">
      <el-form :model="form" label-width="100px">
        <el-row :gutter="12">
          <el-col :span="12">
            <el-form-item label="车牌号"><el-input v-model="form.plate_no" /></el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="品牌"><el-input v-model="form.brand" /></el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="12">
          <el-col :span="12">
            <el-form-item label="型号"><el-input v-model="form.model" /></el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="颜色"><el-input v-model="form.color" /></el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="12">
          <el-col :span="12">
            <el-form-item label="燃油类型">
              <el-select v-model="form.fuel_type" style="width: 100%">
                <el-option label="汽油" value="汽油" />
                <el-option label="柴油" value="柴油" />
                <el-option label="新能源" value="新能源" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="标准油耗"><el-input v-model="form.fuel_consumption_std" type="number" /></el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="12">
          <el-col :span="12">
            <el-form-item label="VIN"><el-input v-model="form.vin" /></el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="发动机号"><el-input v-model="form.engine_no" /></el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="12">
          <el-col :span="12">
            <el-form-item label="初始里程"><el-input v-model="form.initial_mileage" type="number" /></el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="当前里程"><el-input v-model="form.current_mileage" type="number" /></el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="12">
          <el-col :span="12">
            <el-form-item label="年检日期"><el-date-picker v-model="form.annual_inspection_date" type="date" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 100%" /></el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="保险日期"><el-date-picker v-model="form.insurance_date" type="date" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 100%" /></el-form-item>
          </el-col>
        </el-row>

        <el-divider content-position="left">凭证附件</el-divider>
        <template v-if="form.id">
          <el-row :gutter="12">
            <el-col :span="12">
              <el-form-item label="年检合格证">
                <div class="attachment-area">
                  <template v-if="getAttachment('inspection_cert')">
                    <div class="attachment-info">
                      <el-link type="primary" :href="`/uploads/${getAttachment('inspection_cert').stored_name}`" target="_blank">
                        {{ getAttachment('inspection_cert').original_name }}
                      </el-link>
                      <el-button size="small" text type="danger" @click="removeAttachment('inspection_cert', getAttachment('inspection_cert').id)" :loading="uploading.inspection_cert">删除</el-button>
                    </div>
                  </template>
                  <el-upload
                    ref="uploadInspectionRef"
                    :show-file-list="false"
                    :auto-upload="false"
                    :on-change="(f) => handleFileChange(f, 'inspection_cert')"
                    accept=".jpg,.jpeg,.png,.pdf,.bmp,.webp"
                  >
                    <el-button size="small" :loading="uploading.inspection_cert">
                      {{ getAttachment('inspection_cert') ? '重新上传' : '上传附件' }}
                    </el-button>
                  </el-upload>
                  <div class="upload-hint">支持 jpg/jpeg/png/pdf/bmp/webp，最大 10MB</div>
                  <div v-if="uploadErrors.inspection_cert" class="upload-error">{{ uploadErrors.inspection_cert }}</div>
                </div>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="保险单">
                <div class="attachment-area">
                  <template v-if="getAttachment('insurance_policy')">
                    <div class="attachment-info">
                      <el-link type="primary" :href="`/uploads/${getAttachment('insurance_policy').stored_name}`" target="_blank">
                        {{ getAttachment('insurance_policy').original_name }}
                      </el-link>
                      <el-button size="small" text type="danger" @click="removeAttachment('insurance_policy', getAttachment('insurance_policy').id)" :loading="uploading.insurance_policy">删除</el-button>
                    </div>
                  </template>
                  <el-upload
                    ref="uploadInsuranceRef"
                    :show-file-list="false"
                    :auto-upload="false"
                    :on-change="(f) => handleFileChange(f, 'insurance_policy')"
                    accept=".jpg,.jpeg,.png,.pdf,.bmp,.webp"
                  >
                    <el-button size="small" :loading="uploading.insurance_policy">
                      {{ getAttachment('insurance_policy') ? '重新上传' : '上传附件' }}
                    </el-button>
                  </el-upload>
                  <div class="upload-hint">支持 jpg/jpeg/png/pdf/bmp/webp，最大 10MB</div>
                  <div v-if="uploadErrors.insurance_policy" class="upload-error">{{ uploadErrors.insurance_policy }}</div>
                </div>
              </el-form-item>
            </el-col>
          </el-row>
        </template>
        <template v-else>
          <el-alert type="info" :closable="false" description="请先保存车辆信息后再上传凭证附件" />
        </template>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit" :loading="submitting">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { CircleCheckFilled, CircleCloseFilled } from '@element-plus/icons-vue'
import { listVehicles, createVehicle, updateVehicle, deleteVehicle, uploadAttachment, deleteAttachment } from '../api/vehicle.js'
import { useUserStore } from '../stores/user.js'

const userStore = useUserStore()
const list = ref([])
const filterStatus = ref('')
const dialogVisible = ref(false)
const form = ref({})
const submitting = ref(false)
const attachments = ref([])
const uploading = reactive({ inspection_cert: false, insurance_policy: false })
const uploadErrors = reactive({ inspection_cert: '', insurance_policy: '' })
const uploadInspectionRef = ref(null)
const uploadInsuranceRef = ref(null)

const filteredList = computed(() => {
  if (!filterStatus.value) return list.value
  return list.value.filter(v => v.status === filterStatus.value)
})

function fmtDate(d) {
  if (!d) return '-'
  return d.split('T')[0]
}

function statusText(s) {
  const map = { available: '可用', on_duty: '出车中', in_repair: '维修中' }
  return map[s] || s
}

function statusType(s) {
  const map = { available: 'success', on_duty: 'warning', in_repair: 'danger' }
  return map[s] || 'info'
}

function hasAttachment(row, fileType) {
  return row.attachments && row.attachments.length > 0 && row.attachments.some(a => a.file_type === fileType)
}

function getAttachment(fileType) {
  return attachments.value.find(a => a.file_type === fileType)
}

async function load() {
  list.value = await listVehicles()
}

function openDialog(row = null) {
  uploadErrors.inspection_cert = ''
  uploadErrors.insurance_policy = ''
  uploading.inspection_cert = false
  uploading.insurance_policy = false
  if (row) {
    form.value = { ...row }
    attachments.value = row.attachments ? [...row.attachments] : []
  } else {
    form.value = { fuel_type: '汽油', fuel_consumption_std: 0, initial_mileage: 0, current_mileage: 0 }
    attachments.value = []
  }
  dialogVisible.value = true
}

const ALLOWED_EXT = ['.jpg', '.jpeg', '.png', '.pdf', '.bmp', '.webp']
const MAX_SIZE = 10 * 1024 * 1024

function getUploadRef(fileType) {
  return fileType === 'inspection_cert' ? uploadInspectionRef.value : uploadInsuranceRef.value
}

async function handleFileChange(uploadFile, fileType) {
  if (uploading[fileType]) return
  const file = uploadFile.raw
  if (!file) return
  const ext = '.' + (file.name.split('.').pop() || '').toLowerCase()
  if (!ALLOWED_EXT.includes(ext)) {
    uploadErrors[fileType] = `不支持的文件格式 ${ext}，仅支持 jpg/jpeg/png/pdf/bmp/webp`
    const ref = getUploadRef(fileType)
    if (ref && ref.clearFiles) ref.clearFiles()
    return
  }
  if (file.size > MAX_SIZE) {
    uploadErrors[fileType] = '文件大小超过 10MB 限制'
    const ref = getUploadRef(fileType)
    if (ref && ref.clearFiles) ref.clearFiles()
    return
  }
  uploadErrors[fileType] = ''
  uploading[fileType] = true
  try {
    const res = await uploadAttachment(form.value.id, fileType, file)
    const idx = attachments.value.findIndex(a => a.file_type === fileType)
    if (idx >= 0) {
      attachments.value[idx] = res
    } else {
      attachments.value.push(res)
    }
    ElMessage.success('附件上传成功')
    const rowIdx = list.value.findIndex(v => v.id === form.value.id)
    if (rowIdx >= 0) {
      list.value[rowIdx].attachments = [...attachments.value]
    }
  } catch (err) {
    const detail = err.response?.data?.detail || err.message || '上传失败'
    uploadErrors[fileType] = detail
    ElMessage.error(`附件上传失败：${detail}`)
  } finally {
    uploading[fileType] = false
    const ref = getUploadRef(fileType)
    if (ref && ref.clearFiles) ref.clearFiles()
  }
}

async function removeAttachment(fileType, attId) {
  try {
    await ElMessageBox.confirm('确认删除该附件？', '提示', { type: 'warning' })
  } catch {
    return
  }
  uploading[fileType] = true
  try {
    await deleteAttachment(form.value.id, attId)
    attachments.value = attachments.value.filter(a => a.id !== attId)
    uploadErrors[fileType] = ''
    ElMessage.success('附件已删除')
    const rowIdx = list.value.findIndex(v => v.id === form.value.id)
    if (rowIdx >= 0) {
      list.value[rowIdx].attachments = [...attachments.value]
    }
  } catch (err) {
    const detail = err.response?.data?.detail || err.message || '删除失败'
    uploadErrors[fileType] = detail
    ElMessage.error(`附件删除失败：${detail}`)
  } finally {
    uploading[fileType] = false
  }
}

async function submit() {
  submitting.value = true
  try {
    const data = { ...form.value }
    delete data.attachments
    if (data.id) {
      const updated = await updateVehicle(data.id, data)
      attachments.value = updated.attachments ? [...updated.attachments] : []
    } else {
      const created = await createVehicle(data)
      form.value.id = created.id
      attachments.value = []
      ElMessage.info('车辆已创建，现在可以上传凭证附件了')
      submitting.value = false
      await load()
      return
    }
    dialogVisible.value = false
    await load()
  } catch (err) {
    const detail = err.response?.data?.detail || err.message || '保存失败'
    ElMessage.error(`保存失败：${detail}`)
  } finally {
    submitting.value = false
  }
}

async function remove(id) {
  await ElMessageBox.confirm('确认禁用该车辆？', '提示', { type: 'warning' })
  await deleteVehicle(id)
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
.attachment-area { width: 100%; }
.attachment-info { display: flex; align-items: center; gap: 8px; margin-bottom: 6px; }
.attachment-info .el-link { font-size: 13px; max-width: 140px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.upload-hint { color: #909399; font-size: 12px; margin-top: 4px; }
.upload-error { color: #f56c6c; font-size: 12px; margin-top: 4px; line-height: 1.4; }
</style>
