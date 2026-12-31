/// <reference types="vite/client" />

declare global {
  interface Window {
    qt?: { webChannelTransport: unknown }
    QWebChannel?: new (
      transport: unknown,
      callback: (channel: { objects: { appBridge: WebChannelBridge } }) => void,
    ) => unknown
  }
}

export interface WebChannelBridge {
  getState(callback: (value: string) => void): void
  saveConfig(payload: string): boolean
  startBot(): boolean
  stopBot(): boolean
  restartBot(): boolean
  toggleOffscreen(): boolean
  chooseKnowledgeFile(callback: (value: string) => void): void
  addKnowledgeFile(path: string): boolean
  removeKnowledgeDocument(docId: string): boolean
  runSandboxTest(sender: string, message: string, imagePath: string, callback: (value: string) => void): void
  startWindowDrag(): void
  minimizeWindow(): void
  toggleMaximizeWindow(): void
  closeWindow(): void
  sandboxFinished: { connect(callback: (value: string) => void): void }
  stateChanged: { connect(callback: (value: string) => void): void }
  logAppended: { connect(callback: (value: string) => void): void }
  toastRaised: { connect(callback: (value: string) => void): void }
}

export {}
