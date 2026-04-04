import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { formatZAR } from '@/lib/utils';
import type { ImportResult as ImportResultType } from '@/api/imports';

interface ImportResultProps {
  result: ImportResultType;
  onDone: () => void;
}

export function ImportResult({ result, onDone }: ImportResultProps) {
  const isReconciled = result.reconciled;
  const skippedLabel = result.skipped === 1 ? '1 duplicate skipped' : `${result.skipped} duplicates skipped`;

  return (
    <div className="flex flex-col gap-6 py-4">
      <div className="space-y-1">
        <p className="text-sm font-medium">{result.added} transactions imported</p>
        <p className="text-sm text-muted-foreground">{skippedLabel}</p>
      </div>

      <div className="grid grid-cols-2 gap-4 py-4 border-y border-border">
        <div className="space-y-1">
          <p className="text-xs text-muted-foreground uppercase tracking-wider">Opening Balance</p>
          <p className="font-mono font-medium">{formatZAR(result.opening_balance_cents)}</p>
        </div>
        <div className="space-y-1">
          <p className="text-xs text-muted-foreground uppercase tracking-wider">Closing Balance</p>
          <p className="font-mono font-medium">{formatZAR(result.closing_balance_cents)}</p>
        </div>
      </div>

      <div className="space-y-3">
        <div className="flex items-center gap-2">
          {isReconciled ? (
            <Badge className="bg-emerald-500/10 text-emerald-500 border-emerald-500/20 hover:bg-emerald-500/10">
              Reconciled
            </Badge>
          ) : (
            <Badge className="bg-amber-500 text-white hover:bg-amber-600 border-none">
              Discrepancy: {formatZAR(result.discrepancy_cents)} {result.discrepancy_cents > 0 ? 'over' : 'under'}
            </Badge>
          )}
        </div>
        
        {!isReconciled && (
          <p className="text-xs text-muted-foreground leading-relaxed">
            The imported totals do not match the statement closing balance. 
            Your data has been saved. Check the statement manually if needed.
          </p>
        )}
      </div>

      <Button onClick={onDone} className="w-full mt-2">
        Back to Accounts
      </Button>
    </div>
  );
}
