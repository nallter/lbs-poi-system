<template>
  <div class="admin-poi">
    <!-- 登录表单 -->
    <div class="login-form" v-if="!isLoggedIn">
      <h2>管理员登录</h2>
      <div class="form-group">
        <label>用户名:</label>
        <input type="text" v-model="loginForm.username" />
      </div>
      <div class="form-group">
        <label>密码:</label>
        <input type="password" v-model="loginForm.password" />
      </div>
      <button @click="login" class="btn primary">登录</button>
      <p v-if="loginError" class="error">{{ loginError }}</p>
    </div>

    <!-- POI管理界面 -->
    <div class="poi-management" v-else>
      <div class="header">
        <h2>POI管理</h2>
        <div class="actions">
          <button @click="showAddForm = true" class="btn primary">新增POI</button>
          <button @click="logout" class="btn secondary">退出登录</button>
        </div>
      </div>

      <!-- 搜索框 -->
      <div class="search-section">
        <div class="search-inputs">
          <div class="search-item">
            <input 
              type="text" 
              v-model="searchForm.name" 
              placeholder="搜索名称"
              @input="handleSearch"
            />
          </div>
          <div class="search-item">
            <select v-model="searchForm.category" @change="handleSearch">
              <option value="">所有类别</option>
              <option value="5A">5A</option>
              <option value="4A">4A</option>
              <option value="3A">3A</option>
              <option value="2A">2A</option>
              <option value="1A">1A</option>
            </select>
          </div>
          <div class="search-item">
            <input 
              type="text" 
              v-model="searchForm.province" 
              placeholder="搜索省份"
              @input="handleSearch"
            />
          </div>
          <button class="btn" @click="resetSearch">重置</button>
        </div>
      </div>

      <!-- POI列表 -->
      <div class="poi-list" v-if="!loading">
        <div v-if="pois.length === 0" class="no-data">
          暂无数据
        </div>
        <table v-else>
          <thead>
            <tr>
              <th>名称</th>
              <th>类别</th>
              <th>省份</th>
              <th>经度</th>
              <th>纬度</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="poi in paginatedPois" :key="poi.id">
              <td>{{ poi.name || '未知' }}</td>
              <td>{{ poi.category || '未分类' }}</td>
              <td>{{ poi.province || '未知' }}</td>
              <td>{{ (poi.coordinates && poi.coordinates.longitude) || poi.longitude || '未知' }}</td>
              <td>{{ (poi.coordinates && poi.coordinates.latitude) || poi.latitude || '未知' }}</td>
              <td class="actions">
                <button @click="editPoi(poi)" class="btn small">编辑</button>
                <button @click="confirmDelete(poi)" class="btn small danger">删除</button>
              </td>
            </tr>
          </tbody>
        </table>
        
        <!-- 分页控件 -->
        <div class="pagination" v-if="filteredPois.length > 0">
          <div class="pagination-info">
            共 {{ filteredPois.length }} 条记录，当前第 {{ currentPage }} 页，共 {{ totalPages }} 页
          </div>
          <div class="pagination-controls">
            <button 
              @click="goToPage(currentPage - 1)" 
              class="btn pagination-btn" 
              :disabled="currentPage === 1"
            >
              上一页
            </button>
            <button 
              @click="goToPage(currentPage + 1)" 
              class="btn pagination-btn" 
              :disabled="currentPage === totalPages"
            >
              下一页
            </button>
            <!-- 添加直接跳转功能 -->
            <div class="page-jumper">
              <span>前往</span>
              <input 
                type="number" 
                v-model.number="jumpToPage" 
                min="1" 
                :max="totalPages" 
                class="page-input"
              />
              <span>页</span>
              <button 
                @click="goToPage(jumpToPage)" 
                class="btn jump-btn" 
                :disabled="!isValidPageNumber(jumpToPage)"
              >
                跳转
              </button>
            </div>
          </div>
        </div>
      </div>
      <div v-else class="loading">加载中...</div>

      <!-- 新增POI表单 -->
      <div class="modal" v-if="showAddForm">
        <div class="modal-content">
          <h3>新增POI</h3>
          <div class="form-group">
            <label>名称:</label>
            <input type="text" v-model="poiForm.name" required />
          </div>
          <div class="form-group">
            <label>类别:</label>
            <input type="text" v-model="poiForm.category" />
          </div>
          <div class="form-group">
            <label>省份:</label>
            <input type="text" v-model="poiForm.province" />
          </div>
          <div class="form-group">
            <label>城市:</label>
            <input type="text" v-model="poiForm.city" />
          </div>
          <div class="form-group">
            <label>地址:</label>
            <input type="text" v-model="poiForm.address" />
          </div>
          <div class="form-group">
            <label>经度:</label>
            <input type="number" v-model="poiForm.longitude" required step="0.000001" />
          </div>
          <div class="form-group">
            <label>纬度:</label>
            <input type="number" v-model="poiForm.latitude" required step="0.000001" />
          </div>
          <div class="form-group">
            <label>描述:</label>
            <textarea v-model="poiForm.description"></textarea>
          </div>
          <div class="form-group">
            <label>图片URL:</label>
            <input type="text" v-model="poiForm.image_url" />
          </div>
          <div class="form-group">
            <label>主页URL:</label>
            <input type="text" v-model="poiForm.homepage_url" />
          </div>
          <div class="form-buttons">
            <button @click="addPoi" class="btn primary">保存</button>
            <button @click="showAddForm = false" class="btn secondary">取消</button>
          </div>
          <p v-if="formError" class="error">{{ formError }}</p>
        </div>
      </div>

      <!-- 编辑POI表单 -->
      <div class="modal" v-if="showEditForm">
        <div class="modal-content">
          <h3>编辑POI</h3>
          <div class="form-group">
            <label>名称:</label>
            <input type="text" v-model="poiForm.name" required />
          </div>
          <div class="form-group">
            <label>类别:</label>
            <input type="text" v-model="poiForm.category" />
          </div>
          <div class="form-group">
            <label>省份:</label>
            <input type="text" v-model="poiForm.province" />
          </div>
          <div class="form-group">
            <label>城市:</label>
            <input type="text" v-model="poiForm.city" />
          </div>
          <div class="form-group">
            <label>地址:</label>
            <input type="text" v-model="poiForm.address" />
          </div>
          <div class="form-group">
            <label>经度:</label>
            <input type="number" v-model="poiForm.longitude" required step="0.000001" />
          </div>
          <div class="form-group">
            <label>纬度:</label>
            <input type="number" v-model="poiForm.latitude" required step="0.000001" />
          </div>
          <div class="form-group">
            <label>描述:</label>
            <textarea v-model="poiForm.description"></textarea>
          </div>
          <div class="form-group">
            <label>图片URL:</label>
            <input type="text" v-model="poiForm.image_url" />
          </div>
          <div class="form-group">
            <label>主页URL:</label>
            <input type="text" v-model="poiForm.homepage_url" />
          </div>
          <div class="form-buttons">
            <button @click="updatePoi" class="btn primary">保存</button>
            <button @click="showEditForm = false" class="btn secondary">取消</button>
          </div>
          <p v-if="formError" class="error">{{ formError }}</p>
        </div>
      </div>

      <!-- 删除确认弹窗 -->
      <div class="modal" v-if="showDeleteConfirm">
        <div class="modal-content delete-confirm">
          <h3>确认删除</h3>
          <p>确定要删除 "{{ poiToDelete?.name }}" 吗？此操作不可撤销。</p>
          <div class="form-buttons">
            <button @click="deletePoi" class="btn danger">确认删除</button>
            <button @click="showDeleteConfirm = false" class="btn secondary">取消</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: "AdminPOI",
  data() {
    return {
      isLoggedIn: false,
      loading: false,
      loginForm: {
        username: "",
        password: ""
      },
      loginError: "",
      pois: [],
      filteredPois: [],
      searchForm: {
        name: "",
        category: "",
        province: ""
      },
      currentPage: 1,
      pageSize: 10,
      jumpToPage: 1,
      poiForm: {
        name: "",
        category: "",
        province: "",
        city: "",
        address: "",
        longitude: null,
        latitude: null,
        description: "",
        image_url: "",
        homepage_url: ""
      },
      editingPoiId: null,
      poiToDelete: null,
      showAddForm: false,
      showEditForm: false,
      showDeleteConfirm: false,
      formError: ""
    };
  },
  mounted() {
    // 检查是否已登录
    const token = localStorage.getItem("jwt");
    if (token) {
      this.isLoggedIn = true;
      this.fetchPois();
    }
  },
  computed: {
    paginatedPois() {
      const start = (this.currentPage - 1) * this.pageSize;
      const end = start + this.pageSize;
      return this.filteredPois.slice(start, end);
    },
    totalPages() {
      return Math.ceil(this.filteredPois.length / this.pageSize);
    }
  },
  methods: {
    // 登录方法
    async login() {
      try {
        this.loginError = "";
        const response = await fetch("http://localhost:5000/auth/login", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(this.loginForm)
        });
        
        const data = await response.json();
        
        if (response.ok && data.access_token) {
          localStorage.setItem("jwt", data.access_token);
          this.isLoggedIn = true;
          this.fetchPois();
        } else {
          this.loginError = data.message || "登录失败，请检查用户名和密码";
        }
      } catch (error) {
        this.loginError = "登录请求失败，请稍后再试";
        console.error("Login error:", error);
      }
    },
    
    // 登出方法
    logout() {
      localStorage.removeItem("jwt");
      this.isLoggedIn = false;
      this.pois = [];
    },
    
    // 获取POI列表
    async fetchPois() {
      try {
        this.loading = true;
        const token = localStorage.getItem("jwt");
        const response = await fetch("/api/pois", {
          headers: {
            "Authorization": `Bearer ${token}`,
            "Content-Type": "application/json"
          }
        });
        
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        console.log("获取到的POI数据:", data); // 添加调试日志
        
        if (Array.isArray(data)) {
          this.pois = data;
        } else if (Array.isArray(data.data)) {
          this.pois = data.data;
        } else {
          throw new Error("Invalid data format received");
        }
        
        console.log("处理后的POI数据:", this.pois); // 添加调试日志
        this.filteredPois = [...this.pois];
        
        if (this.pois.length === 0) {
          console.log("警告: 没有获取到POI数据"); // 添加调试日志
        }
      } catch (error) {
        console.error("获取POI数据失败:", error);
        this.pois = [];
        this.filteredPois = [];
      } finally {
        this.loading = false;
      }
    },
    
    // 新增POI
    async addPoi() {
      try {
        this.formError = "";
        const token = localStorage.getItem("jwt");
        
        // 验证必填字段
        if (!this.poiForm.name || !this.poiForm.longitude || !this.poiForm.latitude) {
          this.formError = "名称、经度和纬度为必填项";
          return;
        }
        
        const response = await fetch("http://localhost:5000/api/pois", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "Authorization": `Bearer ${token}`
          },
          body: JSON.stringify(this.poiForm)
        });
        
        if (response.ok) {
          // 重置表单并刷新列表
          this.resetForm();
          this.showAddForm = false;
          this.fetchPois();
        } else {
          const error = await response.json();
          this.formError = error.message || "添加POI失败";
        }
      } catch (error) {
        this.formError = "添加POI请求失败，请稍后再试";
        console.error("Add POI error:", error);
      }
    },
    
    // 编辑POI前的准备
    editPoi(poi) {
      this.editingPoiId = poi.id;
      this.poiForm = {
        name: poi.name,
        category: poi.category,
        province: poi.province,
        city: poi.city,
        address: poi.address,
        longitude: poi.coordinates.longitude,
        latitude: poi.coordinates.latitude,
        description: poi.description,
        image_url: poi.image_url,
        homepage_url: poi.homepage_url
      };
      this.showEditForm = true;
    },
    
    // 更新POI
    async updatePoi() {
      try {
        this.formError = "";
        const token = localStorage.getItem("jwt");
        
        // 验证必填字段
        if (!this.poiForm.name || !this.poiForm.longitude || !this.poiForm.latitude) {
          this.formError = "名称、经度和纬度为必填项";
          return;
        }
        
        const response = await fetch(`http://localhost:5000/api/pois/${this.editingPoiId}`, {
          method: "PUT",
          headers: {
            "Content-Type": "application/json",
            "Authorization": `Bearer ${token}`
          },
          body: JSON.stringify(this.poiForm)
        });
        
        if (response.ok) {
          // 重置表单并刷新列表
          this.resetForm();
          this.showEditForm = false;
          this.fetchPois();
        } else {
          const error = await response.json();
          this.formError = error.message || "更新POI失败";
        }
      } catch (error) {
        this.formError = "更新POI请求失败，请稍后再试";
        console.error("Update POI error:", error);
      }
    },
    
    // 确认删除
    confirmDelete(poi) {
      this.poiToDelete = poi;
      this.showDeleteConfirm = true;
    },
    
    // 删除POI
    async deletePoi() {
      try {
        const token = localStorage.getItem("jwt");
        const response = await fetch(`http://localhost:5000/api/pois/${this.poiToDelete.id}`, {
          method: "DELETE",
          headers: {
            "Authorization": `Bearer ${token}`
          }
        });
        
        if (response.ok) {
          this.showDeleteConfirm = false;
          this.poiToDelete = null;
          this.fetchPois();
        } else {
          const error = await response.json();
          alert(error.message || "删除POI失败");
        }
      } catch (error) {
        alert("删除POI请求失败，请稍后再试");
        console.error("Delete POI error:", error);
      }
    },
    
    // 重置表单
    resetForm() {
      this.poiForm = {
        name: "",
        category: "",
        province: "",
        city: "",
        address: "",
        longitude: null,
        latitude: null,
        description: "",
        image_url: "",
        homepage_url: ""
      };
      this.editingPoiId = null;
      this.formError = "";
    },
    
    // 分页相关方法
    goToPage(page) {
      if (page >= 1 && page <= this.totalPages) {
        this.currentPage = page;
        // 更新跳转输入框的值
        this.jumpToPage = page;
      }
    },
    
    // 验证页码是否有效
    isValidPageNumber(page) {
      return page >= 1 && page <= this.totalPages;
    },

    handleSearch() {
      this.currentPage = 1;
      this.filteredPois = this.pois.filter(poi => {
        const nameMatch = !this.searchForm.name || 
          poi.name.toLowerCase().includes(this.searchForm.name.toLowerCase());
        const categoryMatch = !this.searchForm.category || 
          poi.category === this.searchForm.category;
        const provinceMatch = !this.searchForm.province || 
          poi.province.toLowerCase().includes(this.searchForm.province.toLowerCase());
        return nameMatch && categoryMatch && provinceMatch;
      });
    },

    resetSearch() {
      this.searchForm.name = "";
      this.searchForm.category = "";
      this.searchForm.province = "";
      this.handleSearch();
    }
  }
};
</script>

<style scoped>
.admin-poi {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
  font-family: Arial, sans-serif;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.login-form {
  max-width: 400px;
  margin: 30px auto;
  padding: 20px;
  border: 1px solid #ccc;
  border-radius: 5px;
}

.form-group {
  margin-bottom: 15px;
}

.form-group label {
  display: block;
  margin-bottom: 5px;
  font-weight: bold;
}

.form-group input, .form-group textarea {
  width: 100%;
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
  box-sizing: border-box;
}

.form-group textarea {
  height: 80px;
}

.btn {
  padding: 8px 16px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  margin-right: 10px;
}

.btn.primary {
  background-color: #4CAF50;
  color: white;
}

.btn.secondary {
  background-color: #f1f1f1;
  color: #333;
}

.btn.danger {
  background-color: #f44336;
  color: white;
}

.btn.small {
  padding: 4px 8px;
  font-size: 12px;
}

table {
  width: 100%;
  border-collapse: collapse;
  margin-bottom: 20px;
}

table th, table td {
  padding: 10px;
  text-align: left;
  border-bottom: 1px solid #ddd;
}

table th {
  background-color: #f2f2f2;
}

.actions {
  white-space: nowrap;
}

.modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  background-color: white;
  padding: 20px;
  border-radius: 5px;
  max-width: 500px;
  width: 100%;
  max-height: 90vh;
  overflow-y: auto;
}

.delete-confirm {
  max-width: 400px;
}

.form-buttons {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
}

.error {
  color: red;
  margin-top: 10px;
}

.loading {
  text-align: center;
  padding: 40px;
  color: #409EFF;
  font-size: 14px;
  background: #f8f9fa;
  border-radius: 4px;
  margin: 20px 0;
}

/* 分页样式 */
.pagination {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 20px;
  padding: 10px;
  background-color: #f9f9f9;
  border-radius: 4px;
}

.pagination-info {
  font-size: 14px;
  color: #666;
}

.pagination-controls {
  display: flex;
  gap: 10px;
}

.pagination-btn {
  background-color: #fff;
  border: 1px solid #ddd;
  padding: 5px 10px;
}

.pagination-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.page-jumper {
  display: flex;
  align-items: center;
  margin-left: 15px;
}

.page-input {
  width: 50px;
  padding: 4px;
  margin: 0 5px;
  border: 1px solid #ddd;
  border-radius: 3px;
  text-align: center;
}

.jump-btn {
  margin-left: 5px;
  padding: 4px 8px;
  font-size: 12px;
}

.search-section {
  margin: 20px 0;
  padding: 15px;
  background-color: #f5f5f5;
  border-radius: 4px;
}

.search-inputs {
  display: flex;
  gap: 15px;
  align-items: center;
}

.search-item {
  flex: 1;
}

.search-item input,
.search-item select {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
  outline: none;
  transition: border-color 0.3s;
}

.search-item input:focus,
.search-item select:focus {
  border-color: #409EFF;
}

.search-item select {
  background-color: white;
  cursor: pointer;
}

button.btn {
  padding: 8px 16px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: background-color 0.3s;
}

button.btn:hover {
  opacity: 0.9;
}

button.btn.primary {
  background-color: #409EFF;
  color: white;
}

button.btn.secondary {
  background-color: #909399;
  color: white;
}

.no-data {
  text-align: center;
  padding: 40px;
  color: #909399;
  font-size: 14px;
  background: #f8f9fa;
  border-radius: 4px;
  margin: 20px 0;
}

.error-message {
  color: #F56C6C;
  padding: 10px;
  margin: 10px 0;
  background: #fef0f0;
  border-radius: 4px;
}
</style> 