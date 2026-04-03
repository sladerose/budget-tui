import { Trash2 } from 'lucide-react';
import type { AccountRead } from '@/api/accounts';
import { Card, CardContent, CardFooter } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from '@/components/ui/alert-dialog';

interface AccountCardProps {
  account: AccountRead;
  onDelete: (id: string) => void;
  onUpload: (account: AccountRead) => void;
}

function formatZAR(cents: number | null): string {
  if (cents === null) return 'No imports yet';
  const rands = cents / 100;
  // Format with 2 decimal places, no built-in grouping
  const [intPart, decPart] = rands.toFixed(2).split('.');
  // Insert spaces as thousands separator
  const intFormatted = intPart.replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
  return `R ${intFormatted}.${decPart}`;
}

function formatLastImport(dateStr: string | null): string {
  if (!dateStr) return 'No imports yet';
  const date = new Date(dateStr);
  return `Last import: ${date.toLocaleDateString('en-ZA', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  })}`;
}

export function AccountCard({ account, onDelete, onUpload }: AccountCardProps) {
  const balance = formatZAR(account.balance_cents);
  const lastImport = formatLastImport(account.last_import_date);
  const hasBalance = account.balance_cents !== null;

  return (
    <Card>
      <CardContent className="flex flex-col gap-2">
        <div className="flex items-center gap-2">
          <span className="text-sm font-normal text-foreground">{account.name}</span>
          <Badge variant="outline" className="text-xs text-muted-foreground border-border">
            {account.institution}
          </Badge>
        </div>
        <div className="font-mono text-sm font-semibold text-foreground">
          {hasBalance ? balance : (
            <span className="text-muted-foreground font-normal">No imports yet</span>
          )}
        </div>
        <div className="text-sm text-muted-foreground">
          {lastImport}
        </div>
      </CardContent>
      <CardFooter className="flex justify-end gap-2">
        <Button
          variant="ghost"
          size="sm"
          onClick={() => onUpload(account)}
        >
          Upload Statement
        </Button>
        <AlertDialog>
          <AlertDialogTrigger
            render={
              <Button variant="ghost" size="icon-sm" className="text-destructive hover:text-destructive hover:bg-destructive/10" />
            }
          >
            <Trash2 className="size-4" />
            <span className="sr-only">Delete account</span>
          </AlertDialogTrigger>
          <AlertDialogContent>
            <AlertDialogHeader>
              <AlertDialogTitle>Delete account?</AlertDialogTitle>
              <AlertDialogDescription>
                This will permanently remove the account and all its import history. This cannot be undone.
              </AlertDialogDescription>
            </AlertDialogHeader>
            <AlertDialogFooter>
              <AlertDialogCancel>Cancel</AlertDialogCancel>
              <AlertDialogAction
                variant="destructive"
                onClick={() => onDelete(account.id)}
              >
                Delete Account
              </AlertDialogAction>
            </AlertDialogFooter>
          </AlertDialogContent>
        </AlertDialog>
      </CardFooter>
    </Card>
  );
}
