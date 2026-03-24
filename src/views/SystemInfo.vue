<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const $router = useRouter()
const selectedProduct = ref(null)
const showProductDetail = ref(false)

const featuredProducts = [
  {
    name: '阿克苏冰糖心苹果',
    region: '阿克苏产区',
    price: '8.5',
    img: 'https://images.pexels.com/photos/102104/pexels-photo-102104.jpeg?w=400&h=300&fit=crop',
    desc: '新疆阿克苏冰糖心苹果',
    features: ['皮薄肉脆', '甜度高达16°', '冰糖心结构独特', '富含维生素C'],
    origin: '阿克苏地区位于新疆西部，光照充足，昼夜温差大，是苹果生长的理想环境',
    nutrition: '每100g含维生素C 5.9mg，钾110mg，纤维素2.4g',
    storage: '常温可保存2-3个月，冷藏可保存6个月'
  },
  {
    name: '库尔勒香梨',
    region: '巴州产区',
    price: '12.0',
    img: 'https://images.pexels.com/photos/5632399/pexels-photo-5632399.jpeg?w=400&h=300&fit=crop',
    desc: '国家地理标志产品',
    features: ['皮薄汁多', '香甜可口', '无渣口感', '国家地理标志'],
    origin: '库尔勒香梨产于新疆巴州库尔勒市，已有2000多年的栽培历史',
    nutrition: '每100g含糖类12g，维生素C 5mg，钾116mg',
    storage: '冷藏可保存3-4个月，常温保存1-2周'
  },
  {
    name: '吐鲁番葡萄',
    region: '吐鲁番产区',
    price: '6.8',
    img: 'https://images.pexels.com/photos/1092730/pexels-photo-1092730.jpeg?w=400&h=300&fit=crop',
    desc: '无核白葡萄享誉海内外',
    features: ['无核设计', '甜度高', '皮薄肉厚', '易消化'],
    origin: '吐鲁番是中国葡萄之乡，日照时间长达3000小时',
    nutrition: '每100g含糖类17g，维生素C 4mg，钾191mg',
    storage: '冷藏可保存2-3周，干制后可保存1年'
  },
  {
    name: '哈密瓜',
    region: '哈密产区',
    price: '4.5',
    img: 'https://images.pexels.com/photos/1092730/pexels-photo-1092730.jpeg?w=400&h=300&fit=crop',
    desc: '甜度高、口感好的代表',
    features: ['甜度14-18°', '香气浓郁', '肉质细腻', '营养丰富'],
    origin: '哈密瓜产于新疆哈密地区，光热资源丰富',
    nutrition: '每100g含糖类15g，维生素A 2400IU，钾267mg',
    storage: '常温可保存1-2周，冷藏可保存3-4周'
  },
  {
    name: '若羌红枣',
    region: '巴州产区',
    price: '35.0',
    img: 'https://images.pexels.com/photos/5632399/pexels-photo-5632399.jpeg?w=400&h=300&fit=crop',
    desc: '中国最好的红枣',
    features: ['个大饱满', '核小肉厚', '甜度高', '营养价值高'],
    origin: '若羌红枣产于新疆巴州若羌县，已有3000多年的栽培历史',
    nutrition: '每100g含糖类66g，维生素C 1.2mg，钙79mg，铁1.5mg',
    storage: '常温干燥环境可保存1-2年'
  },
  {
    name: '和田核桃',
    region: '和田产区',
    price: '28.0',
    img: 'https://images.pexels.com/photos/5632399/pexels-photo-5632399.jpeg?w=400&h=300&fit=crop',
    desc: '新疆四大名果之一',
    features: ['个大皮薄', '仁饱味香', '油脂含量高', '营养丰富'],
    origin: '和田核桃产于新疆和田地区，已有2000多年的栽培历史',
    nutrition: '每100g含脂肪65g，蛋白质15g，钙99mg，铁3.2mg',
    storage: '常温干燥环境可保存1-2年'
  },
]

const openProductDetail = (product) => {
  selectedProduct.value = product
  showProductDetail.value = true
}
</script>

<template>
  <div class="system-info">
    <div class="page-header">
      <h2>系统信息</h2>
    </div>

    <div class="content-grid">
      <!-- 产品图片展示 -->
      <div class="glass-panel full-width">
        <h3>新疆特色农产品</h3>
        <div class="products-gallery">
          <div class="product-img-card" v-for="product in featuredProducts" :key="product.name" @click="openProductDetail(product)">
            <div class="img-wrapper">
              <img :src="product.img" :alt="product.name" loading="lazy" />
              <div class="img-overlay">
                <span class="product-region">{{ product.region }}</span>
              </div>
            </div>
            <div class="product-img-info">
              <div class="product-img-name">{{ product.name }}</div>
              <div class="product-img-price">¥{{ product.price }}/kg 起</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 产品详情弹窗 -->
    <el-dialog v-model="showProductDetail" :title="selectedProduct?.name" width="600px" center>
      <div v-if="selectedProduct" class="product-detail">
        <img :src="selectedProduct.img" :alt="selectedProduct.name" class="detail-img" />
        <div class="detail-content">
          <div class="detail-section">
            <h4>产品介绍</h4>
            <p>{{ selectedProduct.desc }}</p>
          </div>
          <div class="detail-section">
            <h4>产地特点</h4>
            <p>{{ selectedProduct.origin }}</p>
          </div>
          <div class="detail-section">
            <h4>主要特性</h4>
            <div class="features-list">
              <el-tag v-for="f in selectedProduct.features" :key="f" type="success" style="margin:4px">{{ f }}</el-tag>
            </div>
          </div>
          <div class="detail-section">
            <h4>营养价值</h4>
            <p>{{ selectedProduct.nutrition }}</p>
          </div>
          <div class="detail-section">
            <h4>保存方法</h4>
            <p>{{ selectedProduct.storage }}</p>
          </div>
          <div class="detail-price">
            <span class="price-label">参考价格：</span>
            <span class="price-value">¥{{ selectedProduct.price }}/kg</span>
          </div>
        </div>
      </div>
      <template #footer>
        <el-button @click="showProductDetail = false">关闭</el-button>
        <el-button type="primary" @click="$router.push('/trade')">立即采购</el-button>
      </template>
    </el-dialog>

  </div>
</template>

<style lang="scss" scoped>
.system-info {
  padding: 20px;
}

.page-header {
  margin-bottom: 20px;
  h2 {
    font-size: 24px;
    color: #fff;
    margin: 0;
  }
}

.content-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 20px;
}

.glass-panel {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
  border-radius: 12px;
  padding: 24px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  h3 {
    color: #fff;
    margin: 0 0 20px 0;
    font-size: 18px;
    font-weight: 600;
  }
}

.products-gallery {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.product-img-card {
  border-radius: 12px;
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.08);
  transition: transform 0.3s, box-shadow 0.3s;
  cursor: pointer;
  &:hover {
    transform: translateY(-6px);
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.4);
  }
}

.img-wrapper {
  position: relative;
  height: 180px;
  overflow: hidden;
  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.4s;
  }
  &:hover img {
    transform: scale(1.1);
  }
}

.img-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.4);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.3s;
  .product-region {
    color: #fff;
    font-size: 14px;
    font-weight: 600;
  }
}

.product-img-card:hover .img-overlay {
  opacity: 1;
}

.product-img-info {
  padding: 12px 16px;
  background: rgba(20, 22, 31, 0.8);
}

.product-img-name {
  color: #fff;
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 4px;
}

.product-img-price {
  color: #67C23A;
  font-size: 14px;
  font-weight: 500;
}

/* 产品详情弹窗 */
.product-detail {
  .detail-img {
    width: 100%;
    height: 300px;
    object-fit: cover;
    border-radius: 8px;
    margin-bottom: 20px;
  }
  .detail-content {
    .detail-section {
      margin-bottom: 16px;
      h4 {
        color: #409EFF;
        font-size: 14px;
        font-weight: 600;
        margin-bottom: 8px;
      }
      p {
        color: #aaa;
        font-size: 13px;
        line-height: 1.6;
      }
    }
    .features-list {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }
    .detail-price {
      background: rgba(64,158,255,0.1);
      border: 1px solid rgba(64,158,255,0.3);
      border-radius: 8px;
      padding: 12px 16px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-top: 16px;
      .price-label {
        color: #888;
        font-size: 13px;
      }
      .price-value {
        color: #67C23A;
        font-size: 18px;
        font-weight: bold;
      }
    }
  }
}
</style>
