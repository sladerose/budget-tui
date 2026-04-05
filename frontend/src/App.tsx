import { Routes, Route, Navigate } from 'react-router-dom';
import { AccountsPage } from './pages/AccountsPage';
import { TransactionsPage } from './pages/TransactionsPage';
import RulesPage from './pages/RulesPage';
import { BudgetPage } from './pages/BudgetPage';
import { ReportsPage } from './pages/ReportsPage';
import { LoanProjectionPage } from './pages/LoanProjectionPage';
import { Shell } from './components/Shell';

function App() {
  return (
    <Shell>
      <Routes>
        <Route path="/accounts" element={<AccountsPage />} />
        <Route path="/transactions" element={<TransactionsPage />} />
        <Route path="/rules" element={<RulesPage />} />
        <Route path="/budget" element={<BudgetPage />} />
        <Route path="/reports" element={<ReportsPage />} />
        <Route path="/accounts/:accountId/loans" element={<LoanProjectionPage />} />
        <Route path="*" element={<Navigate to="/accounts" replace />} />
      </Routes>
    </Shell>
  );
}

export default App;
