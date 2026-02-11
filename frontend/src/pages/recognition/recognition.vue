<template>
	<view class="recognition-container">
		<view class="upload-section">
			<view class="upload-area" @click="chooseImage" v-if="!selectedImage">
				<image src="/static/tabbar/analysis.png" class="upload-icon"></image>
				<text class="upload-text">点击上传食物图片</text>
				<text class="upload-hint">支持JPG、PNG格式</text>
			</view>
			
			<view class="preview-section" v-else>
				<image :src="selectedImage" class="preview-image" mode="aspectFill"></image>
				<view class="preview-actions">
					<button type="default" class="reupload-btn" @click="reupload">重新上传</button>
					<button type="primary" class="recognize-btn" @click="recognizeFood">开始识别</button>
				</view>
			</view>
		</view>
		
		<!-- 结果展示区域已移至独立页面 -->
		
		<view class="history-section">
			<view class="section-header">
				<text class="section-title">近期识别记录</text>
				<text class="filter-btn" @click="toggleFilterPopup">筛选</text>
			</view>
			
			<!-- 筛选弹窗 -->
			<view v-if="showFilterPopup" class="filter-popup">
				<view class="popup-backdrop" @click="closeFilterPopup"></view>
				<view class="popup-content">
					<view class="popup-header">
						<text class="popup-title">筛选记录</text>
						<text class="popup-close" @click="closeFilterPopup">取消</text>
					</view>
					<view class="filter-content">
						<view class="filter-item">
							<text class="filter-label">选择日期</text>
							<picker mode="date" :value="filterDate" @change="handleFilterDateChange">
								<view class="picker-container">
									<text>{{ filterDate || '请选择日期' }}</text>
									<text class="picker-arrow">▼</text>
								</view>
							</picker>
						</view>
					</view>
					<view class="popup-footer">
						<text class="reset-btn" @click="clearFilter">重置</text>
						<text class="confirm-btn" @click="applyFilter">确定</text>
					</view>
				</view>
			</view>
			

			
			<view class="history-list" v-if="currentPageRecords && currentPageRecords.length > 0">
				<view class="history-item" v-for="(record, index) in currentPageRecords" :key="index" @click="viewRecordDetail(record)">
					<view class="history-info">
						<text class="history-food">{{ record.food_name }}</text>
						<text class="history-time">{{ formatTime(record.created_at) }}</text>
					</view>
					<view class="history-score" :class="{
						'score-high': record.recommendation_score >= 8,
						'score-medium': record.recommendation_score >= 5 && record.recommendation_score < 8,
						'score-low': record.recommendation_score < 5
					}">
						{{ record.recommendation_score }}分
					</view>
				</view>
			</view>
			
			<view class="empty-history" v-else>
				<image src="/static/tabbar/analysis.png" class="empty-icon"></image>
				<text class="empty-text">暂无识别记录</text>
			</view>
			
			<!-- 分页控件 -->
			<view class="pagination" v-if="totalPages > 1">
				<text class="page-btn" @click="prevPage" :class="{ disabled: currentPage === 1 }">上一页</text>
				<text class="page-info">第 {{ currentPage }} 页，共 {{ totalPages }} 页</text>
				<text class="page-btn" @click="nextPage" :class="{ disabled: currentPage === totalPages }">下一页</text>
			</view>
		</view>
		
		<uni-loading-icon v-if="loading" text="识别中..."></uni-loading-icon>
	</view>
</template>

<script>
export default {
	data() {
		return {
			selectedImage: '',
			loading: false,
			recentRecords: [],
			// 分页相关
			currentPage: 1,
			pageSize: 5,
			totalRecords: 0,
			// 筛选相关
			filterDate: '',
			showFilterPopup: false
		}
	},
	mounted() {
		this.fetchRecentRecords()
	},
	computed: {
		// 计算当前页显示的记录
		currentPageRecords() {
			// 先应用筛选
			let filteredRecords = this.recentRecords;
			if (this.filterDate) {
				filteredRecords = filteredRecords.filter(record => {
					const recordDate = new Date(record.created_at).toISOString().split('T')[0];
					return recordDate === this.filterDate;
				});
			}
			
			// 更新总记录数
			this.totalRecords = filteredRecords.length;
			
			// 计算分页
			const start = (this.currentPage - 1) * this.pageSize;
			const end = start + this.pageSize;
			return filteredRecords.slice(start, end);
		},
		// 计算总页数
		totalPages() {
			return Math.ceil(this.totalRecords / this.pageSize);
		}
	},
	methods: {
		chooseImage() {
			uni.chooseImage({
				count: 1,
				sizeType: ['compressed'],
				sourceType: ['album', 'camera'],
				success: (res) => {
					this.selectedImage = res.tempFilePaths[0]
					this.recognitionResult = null
				}
			})
		},
		
		reupload() {
			this.selectedImage = ''
			this.recognitionResult = null
		},
		
		recognizeFood() {
			if (!this.selectedImage) {
				uni.showToast({
					title: '请先上传图片',
					icon: 'none'
				})
				return
			}
			
			uni.showLoading({
				title: '分析中...',
				mask: true
			})
			
			const token = uni.getStorageSync('token')
			if (!token) {
				uni.hideLoading()
				uni.showToast({
					title: '请先登录',
					icon: 'none'
				})
				return
			}
			
			// 上传图片到服务器
			uni.uploadFile({
				url: 'http://127.0.0.1:8000/api/upload/food-image/',
				filePath: this.selectedImage,
				name: 'food_image',
				header: {
					'Authorization': `Bearer ${token}`
				},
				success: (uploadResponse) => {
					if (uploadResponse.statusCode === 200) {
						try {
							const uploadData = JSON.parse(uploadResponse.data)
							
							// 调用食物识别API
							uni.request({
								url: 'http://127.0.0.1:8000/api/food/recognize/',
								method: 'POST',
								header: {
									'Content-Type': 'application/json',
									'Authorization': `Bearer ${token}`
								},
								data: {
									image_path: uploadData.image_path
								},
								success: (recognitionResponse) => {
									console.log('识别响应:', recognitionResponse)
									if (recognitionResponse.statusCode === 200) {
										uni.hideLoading()
										uni.showToast({
											title: '识别成功',
											icon: 'success'
										})
										
										// 检查响应数据格式
										if (recognitionResponse.data) {
											// 将数据存储在本地存储中
											uni.setStorageSync('recognitionResult', recognitionResponse.data)
											// 跳转到结果页面
											uni.navigateTo({
												url: '/pages/recognition/result'
											})
											// 重新获取近期记录
											this.fetchRecentRecords()
										} else {
											uni.hideLoading()
											uni.showToast({
												title: '数据格式错误',
												icon: 'none'
											})
										}
									} else if (recognitionResponse.statusCode === 401) {
										uni.hideLoading()
										// Token过期，跳转到登录页面
										uni.showToast({
											title: '登录已过期，请重新登录',
											icon: 'none'
										})
										uni.removeStorageSync('token')
										uni.removeStorageSync('user')
										uni.navigateTo({
											url: '/pages/login/login'
										})
									} else {
										uni.hideLoading()
										uni.showToast({
											title: '识别失败',
											icon: 'none'
										})
									}
								},
								fail: (error) => {
									uni.hideLoading()
									console.error('识别失败:', error)
									uni.showToast({
										title: '网络错误，请稍后重试',
										icon: 'none'
									})
								}
							})
						} catch (e) {
							uni.hideLoading()
							console.error('数据解析失败:', e)
							uni.showToast({
								title: '数据解析失败',
								icon: 'none'
							})
						}
					} else {
						uni.hideLoading()
						uni.showToast({
							title: '图片上传失败',
							icon: 'none'
						})
					}
				},
				fail: (error) => {
					uni.hideLoading()
					console.error('上传失败:', error)
					uni.showToast({
						title: '网络错误，请稍后重试',
						icon: 'none'
					})
				}
			})
		},
		
		fetchRecentRecords() {
			const token = uni.getStorageSync('token')
			if (!token) {
				console.log('未登录，无法获取历史记录')
				return
			}
			
			uni.request({
				url: 'http://127.0.0.1:8000/api/food/history/',
				method: 'GET',
				header: {
					'Authorization': `Bearer ${token}`
				},
				success: (response) => {
					console.log('获取历史记录成功:', response)
					if (response.statusCode === 200) {
						// 确保返回的数据是数组
						if (Array.isArray(response.data)) {
							this.recentRecords = response.data
						} else if (response.data && response.data.records) {
							// 兼容可能的对象格式
							this.recentRecords = response.data.records
						} else {
							this.recentRecords = []
						}
						console.log('历史记录数据:', this.recentRecords)
						console.log('历史记录长度:', this.recentRecords.length)
					} else if (response.statusCode === 401) {
						// Token过期，跳转到登录页面
						uni.showToast({
							title: '登录已过期，请重新登录',
							icon: 'none'
						})
						uni.removeStorageSync('token')
						uni.removeStorageSync('user')
						uni.navigateTo({
							url: '/pages/login/login'
						})
					}
				},
				fail: (error) => {
					console.log('获取历史记录失败:', error)
					// 网络错误处理
					uni.showToast({
						title: '网络错误，请稍后重试',
						icon: 'none'
					})
				}
			})
		},
		
		viewRecordDetail(record) {
			// 跳转到结果页面并传递记录ID
			uni.navigateTo({
				url: `/pages/recognition/result?recordId=${record.id}`
			})
		},
		
		formatTime(timeString) {
			const date = new Date(timeString)
			const year = date.getFullYear()
			const month = String(date.getMonth() + 1).padStart(2, '0')
			const day = String(date.getDate()).padStart(2, '0')
			const hour = String(date.getHours()).padStart(2, '0')
			const minute = String(date.getMinutes()).padStart(2, '0')
			return `${year}-${month}-${day} ${hour}:${minute}`
		},
		
		getScoreClass(score) {
			if (score >= 8) return 'score-high'
			if (score >= 5) return 'score-medium'
			return 'score-low'
		},
		
		// 分页相关方法
		prevPage() {
			if (this.currentPage > 1) {
				this.currentPage--
			}
		},
		
		nextPage() {
			if (this.currentPage < this.totalPages) {
				this.currentPage++
			}
		},
		
		// 筛选相关方法
		toggleFilterPopup() {
			this.showFilterPopup = !this.showFilterPopup
		},
		
		closeFilterPopup() {
			this.showFilterPopup = false
		},
		
		applyFilter() {
			// 重置到第一页
			this.currentPage = 1
			// 关闭筛选弹窗
			this.showFilterPopup = false
		},
		
		clearFilter() {
			this.filterDate = ''
			// 重置到第一页
			this.currentPage = 1
			// 关闭筛选弹窗
			this.showFilterPopup = false
		},
		
		handleFilterDateChange(e) {
			this.filterDate = e.detail.value
		}
	}
}
</script>

<style scoped>
/* 主题色 */
:root {
	--theme-color: #87CEFA;
	--text-primary: #333333;
	--text-secondary: #666666;
	--text-light: #999999;
	--background-light: #F5F5F5;
	--border-color: #E5E5E5;
	--card-shadow: 0 2rpx 10rpx rgba(0, 0, 0, 0.05);
}

.recognition-container {
	padding: 20rpx;
	padding-bottom: 100rpx;
	background-color: var(--background-light);
}

.upload-section {
	margin-bottom: 30rpx;
}

.upload-area {
	display: flex;
	flex-direction: column;
	align-items: center;
	justify-content: center;
	height: 400rpx;
	background-color: #FFFFFF;
	border-radius: 15rpx;
	border: 2rpx dashed var(--theme-color);
	box-shadow: var(--card-shadow);
	transition: all 0.3s ease;
}

.upload-area:hover {
	border-color: var(--theme-color);
	box-shadow: 0 4rpx 15rpx rgba(135, 206, 250, 0.15);
}

.upload-icon {
	width: 100rpx;
	height: 100rpx;
	margin-bottom: 20rpx;
	opacity: 0.8;
	transition: all 0.3s ease;
}

.upload-area:hover .upload-icon {
	opacity: 1;
	transform: scale(1.05);
}

.upload-text {
	font-size: 26rpx;
	color: var(--text-primary);
	margin-bottom: 10rpx;
	font-weight: 500;
}

.upload-hint {
	font-size: 20rpx;
	color: var(--text-light);
	text-align: center;
	padding: 0 40rpx;
}

.preview-section {
	background-color: #FFFFFF;
	border-radius: 15rpx;
	padding: 20rpx;
	box-shadow: var(--card-shadow);
}

.preview-image {
	width: 100%;
	height: 400rpx;
	border-radius: 10rpx;
	margin-bottom: 20rpx;
}

.preview-actions {
	display: flex;
	justify-content: space-between;
}

.reupload-btn {
	flex: 1;
	margin-right: 10rpx;
	background-color: var(--background-light);
	color: var(--text-secondary);
	border-radius: 10rpx;
	height: 70rpx;
	font-size: 24rpx;
	border: 1rpx solid var(--border-color);
}

.recognize-btn {
	flex: 1;
	margin-left: 10rpx;
	background-color: var(--theme-color);
	color: #FFFFFF;
	border-radius: 10rpx;
	height: 70rpx;
	font-size: 24rpx;
	border: none;
}

.history-section {
	margin-top: 30rpx;
}

.section-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 20rpx;
}

.section-title {
	font-size: 28rpx;
	font-weight: bold;
	color: var(--text-primary);
	padding-left: 10rpx;
	border-left: 4rpx solid var(--theme-color);
}

.filter-btn {
	font-size: 24rpx;
	color: var(--theme-color);
}

.history-list {
	display: flex;
	flex-direction: column;
	gap: 15rpx;
}

.history-item {
	display: flex;
	justify-content: space-between;
	align-items: center;
	background-color: #FFFFFF;
	border-radius: 12rpx;
	padding: 25rpx;
	box-shadow: var(--card-shadow);
	transition: all 0.3s ease;
}

.history-item:hover {
	box-shadow: 0 4rpx 15rpx rgba(135, 206, 250, 0.15);
	transform: translateY(-2rpx);
}

.history-info {
	flex: 1;
}

.history-food {
	font-size: 24rpx;
	font-weight: 500;
	color: var(--text-primary);
	margin-bottom: 8rpx;
	display: block;
}

.history-time {
	font-size: 20rpx;
	color: var(--text-light);
}

.history-score {
	padding: 8rpx 20rpx;
	border-radius: 20rpx;
	font-size: 20rpx;
	font-weight: 500;
}

.score-high {
	background-color: #E6F7EF;
	color: #52C41A;
}

.score-medium {
	background-color: #FFF7E6;
	color: #FAAD14;
}

.score-low {
	background-color: #FFF1F0;
	color: #FF4D4F;
}

.empty-history {
	display: flex;
	flex-direction: column;
	align-items: center;
	justify-content: center;
	background-color: #FFFFFF;
	border-radius: 12rpx;
	padding: 60rpx 20rpx;
	box-shadow: var(--card-shadow);
	margin-top: 20rpx;
}

.empty-icon {
	width: 80rpx;
	height: 80rpx;
	opacity: 0.5;
	margin-bottom: 20rpx;
}

.empty-text {
	font-size: 22rpx;
	color: var(--text-light);
}

/* 分页控件样式 */
.pagination {
	display: flex;
	justify-content: center;
	align-items: center;
	padding: 30rpx 0;
	border-top: 1rpx solid var(--border-color);
	margin-top: 20rpx;
}

.page-btn {
	padding: 10rpx 20rpx;
	margin: 0 20rpx;
	border-radius: 20rpx;
	font-size: 24rpx;
	color: var(--theme-color);
	background-color: rgba(135, 206, 250, 0.1);
	cursor: pointer;
	transition: all 0.3s;
}

.page-btn:hover {
	background-color: rgba(135, 206, 250, 0.2);
}

.page-btn.disabled {
	color: var(--text-light);
	background-color: var(--background-light);
	cursor: not-allowed;
}

.page-info {
	font-size: 22rpx;
	color: var(--text-secondary);
}

/* 筛选弹窗样式 */
.filter-popup {
	position: fixed;
	top: 0;
	left: 0;
	right: 0;
	bottom: 0;
	z-index: 99999;
	pointer-events: auto;
}

.popup-backdrop {
	position: absolute;
	top: 0;
	left: 0;
	right: 0;
	bottom: 0;
	background-color: rgba(0, 0, 0, 0.5);
}

.popup-content {
	position: absolute;
	bottom: 0;
	left: 0;
	right: 0;
	background-color: #FFFFFF;
	border-radius: 20rpx 20rpx 0 0;
	padding: 20rpx;
	max-height: 80vh;
}

.popup-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 20rpx;
	padding-bottom: 15rpx;
	border-bottom: 1rpx solid var(--border-color);
}

.popup-title {
	font-size: 28rpx;
	font-weight: bold;
	color: var(--text-primary);
}

.popup-close {
	font-size: 24rpx;
	color: var(--text-secondary);
	padding: 10rpx;
}

.filter-content {
	margin: 20rpx 0;
}

.filter-item {
	margin-bottom: 30rpx;
}

.filter-label {
	font-size: 26rpx;
	color: var(--text-primary);
	margin-bottom: 10rpx;
	display: block;
}

.picker-container {
	display: flex;
	align-items: center;
	background-color: var(--background-light);
	border-radius: 10rpx;
	padding: 15rpx 20rpx;
	min-width: 200rpx;
	justify-content: space-between;
}

.picker-arrow {
	font-size: 20rpx;
	margin-left: 20rpx;
	opacity: 0.6;
}

.popup-footer {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-top: 30rpx;
	padding-top: 20rpx;
	border-top: 1rpx solid var(--border-color);
}

.reset-btn {
	flex: 1;
	text-align: center;
	padding: 20rpx;
	font-size: 26rpx;
	color: var(--text-secondary);
	border: 1rpx solid var(--border-color);
	border-radius: 10rpx;
	margin-right: 20rpx;
	cursor: pointer;
}

.confirm-btn {
	flex: 1;
	text-align: center;
	font-size: 26rpx;
	color: #FFFFFF;
	background-color: var(--theme-color);
	border-radius: 10rpx;
	cursor: pointer;
	padding: 20rpx;
}
</style>
