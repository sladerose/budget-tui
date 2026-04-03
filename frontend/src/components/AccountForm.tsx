import { useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { createAccount } from '@/api/accounts';
import type { AccountCreate } from '@/api/accounts';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogFooter,
} from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';

interface AccountFormProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onSuccess: () => void;
}

const ACCOUNT_TYPES: { label: string; value: AccountCreate['type'] }[] = [
  { label: 'Transaction Account (Cheque)', value: 'CHEQUE' },
  { label: 'Savings Account', value: 'SAVINGS' },
  { label: 'Loan Account', value: 'LOAN' },
];

export function AccountForm({ open, onOpenChange, onSuccess }: AccountFormProps) {
  const queryClient = useQueryClient();
  const [name, setName] = useState('');
  const [institution, setInstitution] = useState('');
  const [type, setType] = useState<AccountCreate['type']>('CHEQUE');
  const [error, setError] = useState<string | null>(null);

  const mutation = useMutation({
    mutationFn: createAccount,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['accounts'] });
      setName('');
      setInstitution('');
      setType('CHEQUE');
      setError(null);
      onSuccess();
      onOpenChange(false);
    },
    onError: (err: unknown) => {
      const message =
        err instanceof Error ? err.message : 'Failed to create account. Please try again.';
      setError(message);
    },
  });

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!name.trim() || !institution.trim()) return;
    setError(null);
    mutation.mutate({ name: name.trim(), institution: institution.trim(), type });
  }

  function handleDiscard() {
    setName('');
    setInstitution('');
    setType('CHEQUE');
    setError(null);
    onOpenChange(false);
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent showCloseButton={false}>
        <DialogHeader>
          <DialogTitle>Add Account</DialogTitle>
        </DialogHeader>
        <form onSubmit={handleSubmit} className="flex flex-col gap-4 py-2">
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="account-name">Account Name</Label>
            <Input
              id="account-name"
              placeholder="e.g. FNB Premier Cheque"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
              autoFocus
            />
          </div>
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="institution">Institution</Label>
            <Input
              id="institution"
              placeholder="e.g. FNB"
              value={institution}
              onChange={(e) => setInstitution(e.target.value)}
              required
            />
          </div>
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="account-type">Account Type</Label>
            <Select
              value={type}
              onValueChange={(value) => setType(value as AccountCreate['type'])}
            >
              <SelectTrigger id="account-type" className="w-full">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {ACCOUNT_TYPES.map((opt) => (
                  <SelectItem key={opt.value} value={opt.value}>
                    {opt.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          {error && (
            <p className="text-sm text-destructive">{error}</p>
          )}
          <DialogFooter>
            <Button
              type="button"
              variant="ghost"
              onClick={handleDiscard}
              disabled={mutation.isPending}
            >
              Discard
            </Button>
            <Button
              type="submit"
              variant="default"
              disabled={mutation.isPending || !name.trim() || !institution.trim()}
            >
              {mutation.isPending ? 'Adding...' : 'Add Account'}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
