import React from 'react'
import UploadForm from './components/UploadForm'
import History from './components/History'

export default function App() {
  return (
    <div style={{ padding: 20, fontFamily: 'Arial, sans-serif' }}>
      <h1>Transcription UI</h1>
      <UploadForm />
      <hr />
      <History />
    </div>
  )
}
