<template>
	<view class="blood-sugar-container">
		<view class="blood-sugar-header">
			<image src="/static/logo.png" class="header-logo"></image>
			<text class="header-title">血糖管理</text>
		</view>
		
		<view class="blood-sugar-content">
			<view class="form-card">
				<view class="form-item">
					<text class="label">血糖值</text>
					<view class="input-with-unit">
						<input 
							type="number" 
							v-model="form.bloodSugar" 
							placeholder="请输入血糖值" 
							class="input"
						>
						</input>
						<text class="unit">mmol/L</text>
					</view>
				</view>
				
				<view class="form-item">
				<text class="label">测量时间</text>
				<!-- 简单的时间选择器 -->
				<view class="time-picker-container" @click="toggleTimePicker">
					<text class="time-display">{{ formattedTime }}</text>
					<text class="time-arrow">▼</text>
				</view>
				<!-- 时间选择器弹窗 -->
				<view v-if="showTimePicker" class="time-picker-popup">
					<view class="popup-backdrop" @click="closeTimePicker"></view>
					<view class="popup-content">
						<view class="popup-header">
							<text class="popup-title">选择测量时间</text>
							<text class="popup-close" @click="closeTimePicker">取消</text>
						</view>
						<view class="date-time-selector">
							<!-- 简化的日期时间选择器 -->
							<view class="selector-row">
								<text class="selector-label">日期</text>
								<picker mode="date" :value="dateValue" @change="handleDateChange">
									<view class="picker-container">
										<text>{{ dateValue }}</text>
										<text class="picker-arrow">▼</text>
									</view>
								</picker>
							</view>
							<view class="selector-row">
								<text class="selector-label">时间</text>
								<picker mode="time" :value="timeValue" @change="handleTimeChange">
									<view class="picker-container">
										<text>{{ timeValue }}</text>
										<text class="picker-arrow">▼</text>
									</view>
								</picker>
							</view>
						</view>
						<view class="popup-footer">
							<button class="confirm-btn" @click="confirmTimeSelection">确定</button>
						</view>
					</view>
				</view>
			</view>
			
			<view class="form-item">
				<text class="label">测量类型</text>
				<view class="type-toggle">
					<text 
						:class="['toggle-btn', { active: form.measurementType === '饭前' }]"
						@click="form.measurementType = '饭前'"
					>
						饭前
					</text>
					<text 
						:class="['toggle-btn', { active: form.measurementType === '饭后' }]"
						@click="form.measurementType = '饭后'"
					>
						饭后
					</text>
				</view>
			</view>
				
				<button type="primary" class="add-btn" @click="addBloodSugarRecord">添加记录</button>
			</view>
			
			<view class="chart-section">
				<view class="chart-header">
					<text class="chart-title">血糖趋势</text>
					<view class="time-range-toggle">
					<text :class="['toggle-btn', { active: timeRange === 'today' }]" @click="timeRange = 'today'">今日</text>
					<text :class="['toggle-btn', { active: timeRange === 'recent' }]" @click="timeRange = 'recent'">近期</text>
				</view>
				</view>
				<view class="chart-container" v-show="!showTimePicker">
					<uni-ec-canvas class="uni-ec-canvas" id="uni-ec-canvas" ref="canvas" canvas-id="uni-ec-canvas" :ec="ec"></uni-ec-canvas>
				</view>

			</view>
			
			<view class="history-section">
				<view class="section-header">
					<text class="section-title">历史记录</text>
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
				
				<view class="history-list">
					<view class="history-item" v-for="(record, index) in currentPageRecords" :key="index">
						<view class="record-header">
						<text class="record-time">{{ formatTime(record.record_time) }}</text>
						<text class="record-type">{{ record.type }}</text>
					</view>
						<view class="record-content">
							<text class="record-value">{{ record.blood_sugar }}</text>
							<text class="record-unit">mmol/L</text>
						</view>
						<view class="record-footer" v-if="record.insulin_dose">
							<text class="insulin-info">胰岛素剂量: {{ record.insulin_dose }}U</text>
						</view>
						<view class="record-footer" v-else>
							<text class="insulin-info">无需注射胰岛素</text>
						</view>
					</view>
					
					<view class="empty-state" v-if="currentPageRecords.length === 0">
						<text class="empty-text">暂无血糖记录</text>
					</view>
				</view>
				
				<!-- 分页控件 -->
				<view class="pagination" v-if="totalPages > 1">
					<text class="page-btn" @click="prevPage" :class="{ disabled: currentPage === 1 }">上一页</text>
					<text class="page-info">第 {{ currentPage }} 页，共 {{ totalPages }} 页</text>
					<text class="page-btn" @click="nextPage" :class="{ disabled: currentPage === totalPages }">下一页</text>
				</view>
			</view>
		</view>
	</view>
</template>

<script>
// 导入uni-ec-canvas组件
import uniEcCanvas from '@/js_sdk/yanhao-echarts-for-wx/uni-ec-canvas/uni-ec-canvas.vue';
import * as echarts from '@/js_sdk/yanhao-echarts-for-wx/uni-ec-canvas/echarts.js';

let chart = null;

export default {
	components: {
		uniEcCanvas
	},
	data() {
			return {
				form: {
				bloodSugar: '',
				recordTime: '',
				measurementType: '饭前'
			},
				measurementTypes: ['饭前', '饭后'],
				bloodSugarRecords: [],
			timeRange: 'today', // 默认今日
			showTimePicker: false, // 时间选择器显示状态
				chart: null, // echarts实例
				ec: {
				// 是否懒加载
				lazyLoad: true
			},
				// 日期和时间值
			dateValue: '',
			timeValue: '',
			// 分页相关
			currentPage: 1,
			pageSize: 5,
			totalRecords: 0,
			// 筛选相关
			filterDate: '',
			showFilterPopup: false
		}
		},
		computed: {
		formattedTime() {
			const date = new Date(this.form.recordTime);
			const year = date.getFullYear();
			const month = String(date.getMonth() + 1).padStart(2, '0');
			const day = String(date.getDate()).padStart(2, '0');
			const hours = String(date.getHours()).padStart(2, '0');
			return `${year}年${month}月${day}日-${hours}时`;
		},
		// 计算当前页显示的记录
		currentPageRecords() {
			// 先应用筛选
			let filteredRecords = this.bloodSugarRecords;
			if (this.filterDate) {
				filteredRecords = filteredRecords.filter(record => {
					const recordDate = new Date(record.record_time).toISOString().split('T')[0];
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
	mounted() {
		// 初始化表单记录时间
		this.form.recordTime = this.getLocalDateTimeString()
		this.loadBloodSugarRecords()
		// 初始化日期和时间值
		this.updateDateTimeValues()
	},
	
	watch: {
		// 监听timeRange变化，更新图表
		timeRange() {
			// 使用非响应式的chart实例更新图表
			this.updateChart();
		},
		// 监听recordTime变化，更新日期和时间值
		'form.recordTime': {
			handler() {
				this.updateDateTimeValues();
			},
			immediate: true
		}
	},
	

	
	onShow() {
		// 页面显示时，只有当图表实例不存在时才初始化图表
		this.$nextTick(() => {
			if (!this.$chart && this.$refs.canvas) {
				this.$refs.canvas.init(this.initChart);
			}
		});
	},
	
	onResize() {
		// 页面尺寸变化时调整图表大小
		if (this.$chart) {
			this.$chart.resize();
		}
	},
	methods: {
		// 加载血糖记录
		loadBloodSugarRecords() {
			try {
				const token = uni.getStorageSync('token')
				if (!token) {
					console.log('未登录，显示游客模式数据')
					// 在游客模式下显示示例数据
					this.bloodSugarRecords = [
						{
							record_time: new Date().toISOString(),
							blood_sugar: 6.5,
							type: '饭前'
						},
						{
							record_time: new Date(Date.now() - 3600000).toISOString(),
							blood_sugar: 8.2,
							type: '饭后'
						},
						{
							record_time: new Date(Date.now() - 7200000).toISOString(),
							blood_sugar: 5.8,
							type: '饭前'
						}
					]
					this.updateChart()
					return
				}
				
				uni.request({
					url: 'http://127.0.0.1:8000/api/blood-sugar/',
					method: 'GET',
					header: {
						'Authorization': `Bearer ${token}`
					},
					success: (res) => {
						if (res.statusCode === 200) {
							this.bloodSugarRecords = res.data.records
							this.updateChart()
						} else {
							// API调用失败时显示示例数据
							this.showSampleData()
						}
					},
					fail: (err) => {
						console.error('加载血糖记录失败:', err)
						// 网络错误时显示示例数据
						this.showSampleData()
					}
				})
			} catch (error) {
				console.error('加载血糖记录时出错:', error)
				// 系统错误时显示示例数据
				this.showSampleData()
			}
		},
		
		// 显示示例数据
		showSampleData() {
			this.bloodSugarRecords = [
				{
					record_time: new Date().toISOString(),
					blood_sugar: 6.5,
					type: '饭前'
				},
				{
					record_time: new Date(Date.now() - 3600000).toISOString(),
					blood_sugar: 8.2,
					type: '饭后'
				},
				{
					record_time: new Date(Date.now() - 7200000).toISOString(),
					blood_sugar: 5.8,
					type: '饭前'
				}
			]
			this.updateChart()
		},
		
		// 添加血糖记录
		addBloodSugarRecord() {
			if (!this.form.bloodSugar) {
				uni.showToast({
					title: '请输入血糖值',
					icon: 'none'
				})
				return
			}
			
			const bloodSugarValue = parseFloat(this.form.bloodSugar)
			if (isNaN(bloodSugarValue) || bloodSugarValue <= 0) {
				uni.showToast({
					title: '请输入有效的血糖值',
					icon: 'none'
				})
				return
			}
			
			const token = uni.getStorageSync('token')
			if (!token) {
				uni.showToast({
					title: '请先登录',
					icon: 'none'
				})
				return
			}
			
			// 调试日志：查看提交的时间
			console.log('提交的时间:', this.form.recordTime);
			
			uni.request({
				url: 'http://127.0.0.1:8000/api/blood-sugar/',
				method: 'POST',
				header: {
					'Content-Type': 'application/json',
					'Authorization': `Bearer ${token}`
				},
				data: {
					blood_sugar: bloodSugarValue,
					record_time: this.form.recordTime,
					type: this.form.measurementType
				},
				success: (res) => {
					if (res.statusCode === 201 && res.data) {
						// 显示添加成功弹窗
						uni.showModal({
							title: '添加成功',
							content: `您本次的记录值为：${res.data.blood_sugar} mmol/L\n建议胰岛素剂量：${res.data.insulin_dose ? res.data.insulin_dose + 'U' : '无需注射胰岛素'}`,
							showCancel: false,
							confirmText: '确定'
						});
						
						// 重置表单
						this.form.bloodSugar = ''
						this.form.recordTime = this.getLocalDateTimeString()
						this.form.measurementType = '饭前'
						
						// 重新加载记录
						this.loadBloodSugarRecords()
					} else {
						uni.showToast({
							title: '添加失败',
							icon: 'none'
						})
					}
				},
				fail: (err) => {
					console.error('添加血糖记录失败:', err)
					uni.showToast({
						title: '网络错误',
						icon: 'none'
					})
				}
			})
		},
		
		// 初始化图表（uni-ec-canvas组件调用）
		initChart(canvas, width, height, canvasDpr) {
			// 不将chart实例存储在响应式数据中，避免循环引用
			const chartInstance = echarts.init(canvas, null, {
				width: width,
				height: height,
				devicePixelRatio: canvasDpr
			});
			canvas.setChart(chartInstance);
			// 使用非响应式方式存储chart实例
			this.$chart = chartInstance;
			this.updateChart(chartInstance);
			return chartInstance;
		},
		
		// 更新图表
		updateChart(chartInstance) {
			const chart = chartInstance || this.$chart;
			if (!chart) return;
			
			// 处理图表数据
			const filteredRecords = this.getFilteredRecords();
			const dates = [];
			const values = [];
			
			// 按时间排序
			filteredRecords.sort((a, b) => {
				return new Date(a.record_time) - new Date(b.record_time);
			});
			
			// 提取数据
			filteredRecords.forEach(record => {
				// 提取月份和日期，格式化为"月-日"，去掉前导零
				const dateStr = record.record_time.split('T')[0]; // 获取日期部分，如"2026-02-01"
				const [year, month, day] = dateStr.split('-'); // 分割为年、月、日
				const formattedDate = `${parseInt(month)}-${parseInt(day)}`; // 去掉前导零，格式化为"2-1"
				dates.push(formattedDate);
				values.push(record.blood_sugar);
			});
			
			// 图表配置
			const option = {
				tooltip: {
					trigger: 'axis',
					formatter: function(params) {
						return `${params[0].name}<br/>血糖值: ${params[0].value} mmol/L`;
					}
				},
				grid: {
					left: '3%',
					right: '4%',
					bottom: '3%',
					containLabel: true
				},
				xAxis: {
					type: 'category',
					data: dates,
					axisLabel: {
						rotate: 45
					}
				},
				yAxis: {
					type: 'value',
					name: '血糖 (mmol/L)',
					// 自动根据数据范围调整Y轴
					scale: true
				},
				series: [{
					data: values,
					type: 'line',
					name: '血糖值',
					itemStyle: {
						color: '#87CEFA'
					},
					lineStyle: {
						width: 3
					},
					areaStyle: {
						color: {
							type: 'linear',
							x: 0, y: 0, x2: 0, y2: 1,
							colorStops: [{
								offset: 0, color: 'rgba(135, 206, 250, 0.3)'
							}, {
								offset: 1, color: 'rgba(135, 206, 250, 0.1)'
							}]
						}
					}
				}],
				// 当没有数据时显示提示
				title: {
					text: filteredRecords.length === 0 ? (this.timeRange === 'today' ? '今天暂无数据' : '暂无数据') : '',
					textAlign: 'center',
					left: 'center',
					top: 'center',
					textStyle: {
						color: '#999',
						fontSize: 24
					}
				}
			};
			
			// 设置图表配置
			try {
				chart.setOption(option);
			} catch (error) {
				console.error('Chart update error:', error);
			}
		},
		
		// 获取过滤后的记录
		getFilteredRecords() {
			if (this.timeRange === 'today') {
				// 只显示今天的数据
				const today = new Date();
				today.setHours(0, 0, 0, 0);
				const tomorrow = new Date(today);
				tomorrow.setDate(tomorrow.getDate() + 1);
				
				return this.bloodSugarRecords.filter(record => {
					const recordDate = new Date(record.record_time);
					return recordDate >= today && recordDate < tomorrow;
				});
			} else if (this.timeRange === 'recent') {
				// 显示全部数据
				return this.bloodSugarRecords;
			}
			return this.bloodSugarRecords;
		},
		
		
		
		// 销毁图表
		beforeDestroy() {
			if (this.$chart) {
				this.$chart.dispose();
				this.$chart = null;
			}
		},
		
		// 时间选择器已替换为原生picker组件，此方法已移除

		
		// 切换时间选择器显示/隐藏
		toggleTimePicker() {
			this.showTimePicker = !this.showTimePicker;
		},
		
		// 关闭时间选择器
		closeTimePicker() {
			this.showTimePicker = false;
		},
		
		// 日期选择变化
		handleDateChange(e) {
			const selectedDate = e.detail.value;
			const currentTime = this.form.recordTime.split('T')[1];
			this.form.recordTime = `${selectedDate}T${currentTime}`;
		},
		
		// 时间选择变化
		handleTimeChange(e) {
			const selectedTime = e.detail.value;
			const currentDate = this.form.recordTime.split('T')[0];
			this.form.recordTime = `${currentDate}T${selectedTime}`;
		},
		
		// 确认时间选择
		confirmTimeSelection() {
			this.showTimePicker = false;
		},
		
		// 更新日期和时间值
		updateDateTimeValues() {
			try {
				let recordTime = this.form.recordTime;
				// 如果recordTime为空，初始化它
				if (!recordTime) {
					recordTime = this.getLocalDateTimeString();
					this.form.recordTime = recordTime;
				}
				
				const parts = recordTime.split('T');
				this.dateValue = parts[0] || '';
				this.timeValue = parts[1] || '';
			} catch (error) {
				console.error('更新日期时间值时出错:', error);
				// 设置默认值，使用本地日期
				const now = new Date();
				const year = now.getFullYear();
				const month = String(now.getMonth() + 1).padStart(2, '0');
				const day = String(now.getDate()).padStart(2, '0');
				const hours = String(now.getHours()).padStart(2, '0');
				const minutes = String(now.getMinutes()).padStart(2, '0');
				this.dateValue = `${year}-${month}-${day}`;
				this.timeValue = `${hours}:${minutes}`;
				// 同时更新form.recordTime
				this.form.recordTime = `${year}-${month}-${day}T${hours}:${minutes}:00`;
			}
		},
		
		// 上一页
		prevPage() {
			if (this.currentPage > 1) {
				this.currentPage--;
			}
		},
		
		// 下一页
		nextPage() {
			if (this.currentPage < this.totalPages) {
				this.currentPage++;
			}
		},
		
		// 切换筛选弹窗显示/隐藏
		toggleFilterPopup() {
			this.showFilterPopup = !this.showFilterPopup;
		},
		
		// 关闭筛选弹窗
		closeFilterPopup() {
			this.showFilterPopup = false;
		},
		
		// 应用筛选
		applyFilter() {
			// 重置到第一页
			this.currentPage = 1;
			// 关闭筛选弹窗
			this.showFilterPopup = false;
		},
		
		// 清除筛选
		clearFilter() {
			this.filterDate = '';
			// 重置到第一页
			this.currentPage = 1;
			// 关闭筛选弹窗
			this.showFilterPopup = false;
		},
		
		// 处理筛选日期变化
		handleFilterDateChange(e) {
			this.filterDate = e.detail.value;
		},
		
		// 获取本地日期时间字符串（避免时区问题）
		getLocalDateTimeString() {
			const now = new Date();
			const year = now.getFullYear();
			const month = String(now.getMonth() + 1).padStart(2, '0');
			const day = String(now.getDate()).padStart(2, '0');
			const hours = String(now.getHours()).padStart(2, '0');
			const minutes = String(now.getMinutes()).padStart(2, '0');
			return `${year}-${month}-${day}T${hours}:${minutes}:00`;
		},
		
		// 格式化时间为yyyy-mm-dd hh:mm格式
		formatTime(timeString) {
			try {
				const date = new Date(timeString);
				const year = date.getFullYear();
				const month = String(date.getMonth() + 1).padStart(2, '0');
				const day = String(date.getDate()).padStart(2, '0');
				const hours = String(date.getHours()).padStart(2, '0');
				const minutes = String(date.getMinutes()).padStart(2, '0');
				return `${year}-${month}-${day} ${hours}:${minutes}`;
			} catch (error) {
				console.error('格式化时间时出错:', error);
				return timeString;
			}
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

.blood-sugar-container {
	padding: 20rpx;
	padding-bottom: 100rpx;
	background-color: var(--background-light);
}

.blood-sugar-header {
	display: flex;
	align-items: center;
	margin-bottom: 30rpx;
}

.header-logo {
	width: 50rpx;
	height: 50rpx;
	margin-right: 15rpx;
}

.header-title {
	font-size: 32rpx;
	font-weight: bold;
	color: var(--text-primary);
}

.blood-sugar-content {
	padding: 0 20rpx;
}

.form-card {
	background-color: #FFFFFF;
	border-radius: 15rpx;
	padding: 30rpx;
	box-shadow: var(--card-shadow);
	margin-bottom: 30rpx;
}

.form-item {
	margin-bottom: 25rpx;
}

.label {
	font-size: 24rpx;
	color: var(--text-primary);
	margin-bottom: 10rpx;
	display: block;
}

.input {
	width: 100%;
	height: 75rpx;
	background-color: var(--background-light);
	border-radius: 10rpx;
	padding: 0 20rpx;
	font-size: 26rpx;
	border: 1rpx solid var(--border-color);
	box-sizing: border-box;
}

.input-with-unit {
	position: relative;
}

.unit {
	position: absolute;
	right: 20rpx;
	top: 50%;
	transform: translateY(-50%);
	color: var(--text-light);
	font-size: 24rpx;
}

.time-container {
	display: flex;
	align-items: center;
	background-color: var(--background-light);
	border-radius: 10rpx;
	padding: 0 20rpx;
	border: 1rpx solid var(--border-color);
}

.time-display {
			flex: 1;
			font-size: 26rpx;
			color: var(--text-primary);
			padding: 25rpx 0;
		}

		.time-arrow {
				font-size: 20rpx;
				margin-left: 10rpx;
				opacity: 0.6;
			}
			
			.time-picker-container {
			background-color: var(--background-light);
			border-radius: 10rpx;
			padding: 0 20rpx;
			border: 1rpx solid var(--border-color);
			display: flex;
			justify-content: space-between;
			align-items: center;
			height: 75rpx;
			margin-top: 10rpx;
			cursor: pointer;
		}

		.time-display {
			flex: 1;
			font-size: 26rpx;
			color: var(--text-primary);
		}

		.time-arrow {
			font-size: 20rpx;
			margin-left: 10rpx;
			opacity: 0.6;
		}

		/* 时间选择器弹窗样式 */
		.time-picker-popup {
			position: fixed;
			top: 0;
			left: 0;
			right: 0;
			bottom: 0;
			z-index: 99999; /* 增加z-index值，确保在最上层 */
			pointer-events: auto; /* 确保可以点击 */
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

		.date-time-selector {
			margin: 20rpx 0;
		}

		.selector-row {
			display: flex;
			justify-content: space-between;
			align-items: center;
			margin-bottom: 30rpx;
		}

		.selector-label {
			font-size: 26rpx;
			color: var(--text-primary);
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
			margin-top: 30rpx;
			padding-top: 20rpx;
			border-top: 1rpx solid var(--border-color);
		}

		.confirm-btn {
			width: 100%;
			height: 75rpx;
			background-color: var(--theme-color);
			color: #FFFFFF;
			border-radius: 10rpx;
			font-size: 26rpx;
			font-weight: 500;
		}
		
		/* 图表占位符样式 */
		.chart-placeholder {
			height: 400rpx;
			width: 100%;
			background-color: #f5f5f5;
			border-radius: 8rpx;
			display: flex;
			justify-content: center;
			align-items: center;
			color: #999;
			font-size: 24rpx;
		}

		.time-btn {
			background-color: var(--theme-color);
			color: #FFFFFF;
			border-radius: 8rpx;
			font-size: 22rpx;
			padding: 10rpx 20rpx;
			border: none;
		}

.type-toggle {
	display: flex;
	background-color: var(--background-light);
	border-radius: 10rpx;
	padding: 5rpx;
	border: 1rpx solid var(--border-color);
}

.type-toggle .toggle-btn {
	flex: 1;
	text-align: center;
	border-radius: 8rpx;
	font-size: 26rpx;
	color: var(--text-secondary);
	transition: all 0.3s;
}

.type-toggle .toggle-btn.active {
	background-color: var(--theme-color);
	color: #FFFFFF;
}

.add-btn {
	width: 100%;
	height: 75rpx;
	background-color: var(--theme-color);
	color: #FFFFFF;
	border-radius: 10rpx;
	font-size: 26rpx;
	font-weight: 500;
	margin-top: 20rpx;
}

.chart-section {
	background-color: #FFFFFF;
	border-radius: 15rpx;
	padding: 30rpx;
	box-shadow: var(--card-shadow);
	margin-bottom: 30rpx;
}

.chart-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 20rpx;
}

.chart-title {
	font-size: 28rpx;
	font-weight: bold;
	color: var(--text-primary);
}

.time-range-toggle {
	display: flex;
	background-color: var(--background-light);
	border-radius: 20rpx;
	padding: 5rpx;
}

.toggle-btn {
	padding: 10rpx 20rpx;
	border-radius: 15rpx;
	font-size: 22rpx;
	color: var(--text-secondary);
	transition: all 0.3s;
}

.toggle-btn.active {
	background-color: var(--theme-color);
	color: #FFFFFF;
}

.chart-container {
		height: 400rpx;
		width: 100%;
	}

	.chart {
			width: 100%;
			height: 100%;
		}
		
		.uni-ec-canvas {
			width: 100%;
			height: 100%;
			display: block;
		}

.history-section {
	background-color: #FFFFFF;
	border-radius: 15rpx;
	padding: 30rpx;
	box-shadow: var(--card-shadow);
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
}

.filter-btn {
	font-size: 24rpx;
	color: var(--theme-color);
}

.history-list {
	space-y: 20rpx;
}

.history-item {
	padding: 25rpx;
	border-bottom: 1rpx solid var(--border-color);
}

.history-item:last-child {
	border-bottom: none;
}

.record-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 15rpx;
}

.record-time {
	font-size: 22rpx;
	color: var(--text-light);
}

.record-type {
	font-size: 22rpx;
	color: var(--theme-color);
	background-color: rgba(135, 206, 250, 0.1);
	padding: 5rpx 15rpx;
	border-radius: 15rpx;
}

.record-content {
	display: flex;
	align-items: baseline;
	margin-bottom: 15rpx;
}

.record-value {
	font-size: 48rpx;
	font-weight: bold;
	color: var(--text-primary);
}

.record-unit {
	font-size: 24rpx;
	color: var(--text-secondary);
	margin-left: 10rpx;
}

.record-footer {
	font-size: 22rpx;
	color: var(--text-secondary);
}

.empty-state {
			text-align: center;
			padding: 80rpx 0;
			color: var(--text-light);
			font-size: 24rpx;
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
		
		/* 筛选弹窗按钮样式 */
		.filter-popup .reset-btn {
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
		
		.filter-popup .confirm-btn {
			flex: 1;
			text-align: center;
			font-size: 26rpx;
			color: #FFFFFF;
			background-color: var(--theme-color);
			border-radius: 10rpx;
			cursor: pointer;
		}
		
		.filter-popup .popup-footer {
			display: flex;
			justify-content: space-between;
			align-items: center;
			margin-top: 30rpx;
			padding-top: 20rpx;
			border-top: 1rpx solid var(--border-color);
		}
</style>
