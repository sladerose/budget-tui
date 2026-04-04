import { Routes, Route, Navigate } from 'react-router-dom';
import { AccountsPage } from './pages/AccountsPage';
import { TransactionsPage } from './pages/TransactionsPage';
import { Shell } from './components/Shell';

function App() {
  return (
    <Shell>
      <Routes>
        <Route path="/accounts" element={<AccountsPage />} />
        <Route path="/transactions" element={<TransactionsPage />} />
        <Route path="*" element={<Navigate to="/accounts" replace />} />
      </Routes>
    </Shell>
  );
}

export default App;
