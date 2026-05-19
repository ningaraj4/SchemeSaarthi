import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar'
import Home from './pages/Home'
import ProfileSetup from './pages/ProfileSetup'
import Auth from './pages/Auth'
import MySchemes from './pages/MySchemes'
import NotifyMe from './pages/NotifyMe'
import Assistant from './pages/Assistant'
import './index.css'

export default function App() {
  return (
    <BrowserRouter>
      <Navbar />
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/auth" element={<Auth />} />
        <Route path="/profile" element={<ProfileSetup />} />
        <Route path="/my-schemes" element={<MySchemes />} />
        <Route path="/notify-me" element={<NotifyMe />} />
        <Route path="/assistant" element={<Assistant />} />
      </Routes>
    </BrowserRouter>
  )
}
