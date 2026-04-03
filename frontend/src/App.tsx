import { Routes, Route, Navigate } from 'react-router-dom';
import { AccountsPage } from './pages/AccountsPage';

function App() {
  return (
    <Routes>
      <Route path="/accounts" element={<AccountsPage />} />
      <Route path="*" element={<Navigate to="/accounts" replace />} />
    </Routes>
  );
}

export default App;
