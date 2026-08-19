import { defineConfig, type UserConfigExport } from '@tarojs/cli'

import devConfig from './dev'
import prodConfig from './prod'

const apiBaseUrl = process.env.TARO_APP_API_BASE_URL || 'http://127.0.0.1:8000'

export default defineConfig<'webpack5'>(async (merge, { mode }) => {
  const baseConfig: UserConfigExport<'webpack5'> = {
    projectName: 'ai-exercises-mini-program',
    date: '2026-8-18',
    designWidth: 375,
    deviceRatio: {
      375: 2,
      640: 2.34,
      750: 1,
      828: 1.81
    },
    sourceRoot: 'src',
    outputRoot: 'dist',
    framework: 'react',
    compiler: 'webpack5',
    cache: { enable: false },
    defineConstants: {
      TARO_APP_API_BASE_URL: JSON.stringify(apiBaseUrl)
    },
    mini: {
      postcss: {
        pxtransform: { enable: true },
        url: { enable: true, config: { limit: 1024 } },
        cssModules: { enable: false }
      }
    }
  }

  return merge({}, baseConfig, mode === 'development' ? devConfig : prodConfig)
})
