<template>
  <div class="data-management">
    <div class="page-header">
      <h2>数据管理</h2>
      <div style="display:flex; gap:8px; align-items:center;">
        <el-tag v-if="isBuyer" type="info">采购商只读</el-tag>
        <el-button v-if="canManageProducts" type="primary" @click="showAddDialog = true">
          <el-icon><Plus /></el-icon>
          添加产品
        </el-button>
      </div>
    </div>

    <div class="glass-panel">
      <el-table :data="products" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="产品名称" width="150" />
        <el-table-column prop="category_display" label="品类" width="120" />
        <el-table-column prop="region" label="产区" width="150" />
        <el-table-column prop="current_price" label="当前价格" width="120">
          <template #default="{ row }">
            <span class="price">¥{{ row.current_price }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="stock" label="库存" width="100">
          <template #default="{ row }">
            {{ row.stock }} {{ row.unit }}
          </template>
        </el-table-column>
        <el-table-column v-if="canManageProducts" label="操作" width="200">
          <template #default="{ row }">
            <el-button size="small" @click="handleEdit(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 添加/编辑对话框 -->
    <el-dialog 
      v-if="canManageProducts"
      v-model="showAddDialog" 
      :title="editingProduct ? '编辑产品' : '添加产品'"
      width="500px"
    >
      <el-form :model="productForm" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="产品名称" prop="name">
          <el-input v-model="productForm.name" placeholder="请输入产品名称" />
        </el-form-item>
        <el-form-item label="品类" prop="category">
          <el-select v-model="productForm.category" placeholder="请选择品类" style="width: 100%">
            <el-option label="水果" value="fruit" />
            <el-option label="蔬菜" value="vegetable" />
            <el-option label="粮食" value="grain" />
            <el-option label="畜牧" value="livestock" />
            <el-option label="干果" value="dryfruit" />
          </el-select>
        </el-form-item>
        <el-form-item label="产区" prop="region">
          <el-select v-model="productForm.region" placeholder="请选择产区" style="width: 100%">
            <el-option label="阿克苏" value="阿克苏" />
            <el-option label="喀什" value="喀什" />
            <el-option label="和田" value="和田" />
            <el-option label="伊犁" value="伊犁" />
            <el-option label="吐鲁番" value="吐鲁番" />
            <el-option label="哈密" value="哈密" />
            <el-option label="巴州" value="巴州" />
            <el-option label="塔城" value="塔城" />
          </el-select>
        </el-form-item>
        <el-form-item label="当前价格" prop="current_price">
          <el-input-number 
            v-model="productForm.current_price" 
            :min="0" 
            :precision="2"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="库存" prop="stock">
          <el-input-number 
            v-model="productForm.stock" 
            :min="0"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="单位" prop="unit">
          <el-select v-model="productForm.unit" placeholder="请选择单位" style="width: 100%">
            <el-option label="kg" value="kg" />
            <el-option label="吨" value="吨" />
            <el-option label="箱" value="箱" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSave" :loading="saving">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { getProducts, getMyProducts, createProduct, updateProduct, deleteProduct } from '@/api/products'
import { useUserStore } from '@/stores/user'

const loading = ref(false)
const saving = ref(false)
const showAddDialog = ref(false)
const editingProduct = ref(null)
const formRef = ref(null)
const products = ref([])
const userStore = useUserStore()
const canManageProducts = computed(() => userStore.role === 'cooperative' || userStore.isAdmin)
const isBuyer = computed(() => userStore.role === 'buyer')

const productForm = reactive({
  name: '',
  category: '',
  region: '',
  current_price: 0,
  stock: 0,
  unit: 'kg'
})

const rules = {
  name: [{ required: true, message: '请输入产品名称', trigger: 'blur' }],
  category: [{ required: true, message: '请选择品类', trigger: 'change' }],
  region: [{ required: true, message: '请选择产区', trigger: 'change' }],
  current_price: [{ required: true, message: '请输入价格', trigger: 'blur' }],
  stock: [{ required: true, message: '请输入库存', trigger: 'blur' }],
  unit: [{ required: true, message: '请选择单位', trigger: 'change' }]
}

const fetchProducts = async () => {
  loading.value = true
  try {
    if (canManageProducts.value && !userStore.isAdmin) {
      products.value = await getMyProducts()
    } else {
      products.value = await getProducts()
    }
  } catch (error) {
    ElMessage.error('获取产品列表失败')
  } finally {
    loading.value = false
  }
}

const handleEdit = (row) => {
  if (!canManageProducts.value) {
    ElMessage.warning('采购商无权编辑产品')
    return
  }
  editingProduct.value = row
  Object.assign(productForm, row)
  showAddDialog.value = true
}

const handleDelete = async (row) => {
  if (!canManageProducts.value) {
    ElMessage.warning('采购商无权删除产品')
    return
  }
  try {
    await ElMessageBox.confirm('确定要删除该产品吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await deleteProduct(row.id)
    ElMessage.success('删除成功')
    fetchProducts()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('删除失败')
  }
}

const handleSave = async () => {
  if (!canManageProducts.value) {
    ElMessage.warning('采购商无权新增产品')
    return
  }
  await formRef.value.validate(async (valid) => {
    if (valid) {
      saving.value = true
      try {
        if (editingProduct.value) {
          await updateProduct(editingProduct.value.id, productForm)
          ElMessage.success('更新成功')
        } else {
          await createProduct(productForm)
          ElMessage.success('添加成功')
        }
        showAddDialog.value = false
        editingProduct.value = null
        fetchProducts()
      } catch (error) {
        const msg = error.response?.data?.error || '保存失败，请确认后端服务已启动'
        ElMessage.error(msg)
      } finally {
        saving.value = false
      }
    }
  })
}

onMounted(() => {
  fetchProducts()
})
</script>

<style scoped lang="scss">
.data-management {
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  
  h2 {
    font-size: 24px;
    color: #fff;
    margin: 0;
  }
}

.glass-panel {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.price {
  color: #67c23a;
  font-weight: 600;
}

:deep(.el-table) {
  background: transparent;
  color: #fff;
  
  th, td {
    background: transparent;
    border-color: rgba(255, 255, 255, 0.1);
  }
  
  th {
    color: rgba(255, 255, 255, 0.8);
  }
  
  tr:hover > td {
    background: rgba(255, 255, 255, 0.05);
  }
}

:deep(.el-dialog) {
  background: rgba(20, 25, 40, 0.95);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  
  .el-dialog__header {
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  }
  
  .el-dialog__title {
    color: #fff;
  }
}
</style>
