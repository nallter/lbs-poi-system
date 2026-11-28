<template>
  <div class="app">
    <div class="mapContainer">
      <component :is="comp"></component>
    </div>
    <div class="poi-admin-button" @click="toggleView" :class="{ active: this.comp === 'AdminPOI' }">
      <span class="icon">{{ this.comp === 'AdminPOI' ? '🗺️' : '📋' }}</span>
      <span class="text">{{ this.comp === 'AdminPOI' ? '返回地图' : 'POI管理' }}</span>
    </div>
  </div>
</template>

<script>
import Old from "./Old";
import New from "./New";
import AdminPOI from "./AdminPOI";

export default {
  components: {
    New,
    Old,
    AdminPOI
  },
  data() {
    return {
      comp: "New",
      previousView: "New"
    };
  },
  methods: {
    toggleView() {
      if (this.comp === 'AdminPOI') {
        this.comp = this.previousView;
      } else {
        this.previousView = this.comp;
        this.comp = 'AdminPOI';
      }
    }
  }
};
</script>

<style scoped>
.poi-admin-button {
  position: fixed;
  right: 20px;
  bottom: 20px;
  display: flex;
  align-items: center;
  padding: 10px 16px;
  background-color: #fff;
  border: 1px solid #ddd;
  border-radius: 30px;
  box-shadow: 0 3px 10px rgba(0, 0, 0, 0.1);
  cursor: pointer;
  transition: all 0.3s ease;
  z-index: 1000;
}

.poi-admin-button:hover {
  background-color: #f5f5f5;
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(0, 0, 0, 0.15);
}

.poi-admin-button.active {
  background-color: #4CAF50;
  color: white;
  border-color: #4CAF50;
}

.poi-admin-button .icon {
  font-size: 18px;
  margin-right: 8px;
}

.poi-admin-button .text {
  font-weight: 500;
  font-size: 14px;
  letter-spacing: 0.5px;
}
</style>