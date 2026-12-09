import { BrowserRouter, Route, Routes } from 'react-router-dom'
import './styles/App.css'
import Login from './pages/LoginPage'
import Dashboard from './pages/DashboardPage'

function App() {

  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/" element={<Dashboard />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App
