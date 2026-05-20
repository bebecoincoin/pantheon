import { Route, Routes, Navigate } from 'react-router-dom';
import AppLayout from './pages/AppLayout';
import Dashboard from './pages/Dashboard';
import Hardware from './pages/Hardware';
import ImageLab from './pages/ImageLab';
import QuickTools from './pages/QuickTools';
import CategoryPage from './pages/CategoryPage';
import Settings from './pages/Settings';
import Creator from './pages/Creator';

export default function App() {
  return (
    <div className="h-full bg-app subtle-grid">
      <Routes>
        <Route path="/" element={<AppLayout />}>
          <Route index element={<Dashboard />} />
          <Route path="hardware" element={<Hardware />} />
          <Route path="image-lab" element={<ImageLab />} />
          <Route path="quick-tools" element={<QuickTools />} />
          <Route path="category/:id" element={<CategoryPage />} />
          <Route path="settings" element={<Settings />} />
          <Route path="creator" element={<Creator />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </div>
  );
}
