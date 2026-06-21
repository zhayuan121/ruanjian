/// <reference types="vite/client" />

declare module '*.vue' {
  import type { DefineComponent } from 'vue'
  const component: DefineComponent<{}, {}, any>
  export default component
}

// 扩展 Window 类型以支持 Web Speech API
interface Window {
  SpeechRecognition: any;
  webkitSpeechRecognition: any;
}
