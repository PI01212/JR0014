<script>
	export default {
		onLaunch: function() {
			console.log('App Launch')
			// 全局错误处理
			this.setupGlobalErrorHandler()
		},
		onShow: function() {
			console.log('App Show')
		},
		onHide: function() {
			console.log('App Hide')
		},
		methods: {
			setupGlobalErrorHandler() {
				// 全局错误处理
				if (typeof wx !== 'undefined') {
					// 微信小程序错误处理
					wx.onError(function(err) {
						console.error('全局错误:', err)
						// 忽略安全信息获取错误，这是微信小程序游客模式的正常现象
						if (err.errMsg && err.errMsg.includes('webapi_getwxaasyncsecinfo:fail')) {
							console.log('安全信息获取失败，进入游客模式')
							return
						}
					})
				}
				
				// 全局未捕获异常处理
				if (typeof window !== 'undefined') {
					window.onerror = function(message, source, lineno, colno, error) {
						console.error('全局未捕获异常:', message, error)
						return true // 防止默认处理
					}
				}
			}
		}
	}
</script>

<style>
	/*每个页面公共css */
</style>
