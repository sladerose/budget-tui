import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { listAccounts, deleteAccount } from '@/api/accounts';
import type { AccountRead } from '@/api/accounts';
import { AccountCard } from '@/components/AccountCard';
import { AccountForm } from '@/components/AccountForm';
import { ImportForm } from '@/components/ImportForm';
import { BulkImportModal } from '@/components/BulkImportModal';
import { Button } from '@/components/ui/button';
import { Upload } from 'lucide-react';

const GROUPS: { label: string; type: AccountRead['type'] }[] = [
  { label: 'Transaction Accounts', type: 'CHEQUE' },
  { label: 'Savings Accounts', type: 'SAVINGS' },
  { label: 'Loans', type: 'LOAN' },
];

export function AccountsPage() {
  const queryClient = useQueryClient();
  const [addOpen, setAddOpen] = useState(false);
  const [bulkOpen, setBulkOpen] = useState(false);
  const [uploadTarget, setUploadTarget] = useState<AccountRead | null>(null);

  const { data: accounts, isLoading, isError, refetch } = useQuery({
    queryKey: ['accounts'],
    queryFn: listAccounts,
  });

  const deleteMutation = useMutation({
    mutationFn: deleteAccount,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['accounts'] });
    },
  });

  if (isLoading) {
    return (
      <div className="max-w-[768px] mx-auto px-8 py-8">
        <div className="flex justify-between items-center mb-4">
          <h1 className="text-xl font-semibold">Accounts</h1>
          <Button disabled>Add Account</Button>
        </div>
        <div className="flex flex-col gap-3">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-24 rounded-xl bg-card animate-pulse" />
          ))}
        </div>
      </div>
    );
  }

  if (isError) {
    return (
      <div className="max-w-[768px] mx-auto px-8 py-8">
        <div className="flex justify-between items-center mb-4">
          <h1 className="text-xl font-semibold">Accounts</h1>
          <Button onClick={() => setAddOpen(true)}>Add Account</Button>
        </div>
        <div className="text-center mt-16">
          <p className="text-destructive font-medium mb-2">Failed to load accounts.</p>
          <Button variant="outline" onClick={() => void refetch()}>
            Retry
          </Button>
        </div>
      </div>
    );
  }

  const accountList = accounts ?? [];
  const isEmpty = accountList.length === 0;

  return (
    <div className="max-w-[768px] mx-auto px-8 py-8">
      <div className="flex justify-between items-center mb-4">
        <h1 className="text-xl font-semibold">Accounts</h1>
        <div className="flex gap-2">
          <Button variant="outline" onClick={() => setBulkOpen(true)}>
            <Upload className="size-4 mr-2" />
            Bulk Import
          </Button>
          <Button onClick={() => setAddOpen(true)}>Add Account</Button>
        </div>
      </div>

      {isEmpty ? (
        <div className="flex flex-col items-center mt-16 gap-3">
          <p className="text-xl font-semibold">No accounts yet.</p>
          <p className="text-muted-foreground text-sm">
            Add your first account to get started.
          </p>
          <Button onClick={() => setAddOpen(true)} className="mt-2">
            Add Account
          </Button>
        </div>
      ) : (
        <div className="flex flex-col">
          {GROUPS.map((group, groupIndex) => {
            const grouped = accountList.filter((a) => a.type === group.type);
            if (grouped.length === 0) return null;
            return (
              <div key={group.type} className={groupIndex > 0 ? 'mt-8' : 'mt-4'}>
                <p className="text-sm text-muted-foreground mb-3">{group.label}</p>
                <div className="flex flex-col gap-3">
                  {grouped.map((account) => (
                    <AccountCard
                      key={account.id}
                      account={account}
                      onDelete={(id) => deleteMutation.mutate(id)}
                      onUpload={(acct) => setUploadTarget(acct)}
                    />
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      )}

      <AccountForm
        open={addOpen}
        onOpenChange={setAddOpen}
        onSuccess={() => setAddOpen(false)}
      />

      <ImportForm
        account={uploadTarget}
        open={uploadTarget !== null}
        onOpenChange={(open) => { if (!open) setUploadTarget(null); }}
        onSuccess={() => queryClient.invalidateQueries({ queryKey: ['accounts'] })}
      />

      <BulkImportModal
        open={bulkOpen}
        onOpenChange={setBulkOpen}
      />
    </div>
  );
}
