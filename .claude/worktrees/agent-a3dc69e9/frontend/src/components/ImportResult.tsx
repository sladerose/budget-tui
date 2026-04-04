import type { ImportResult } from '@/api/imports';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';

interface ImportResultProps {
  result: ImportResult;
  onDone: () => void;
}

function formatZAR(cents: number): string {
  const rands = Math.abs(cents) / 100;
  const [intPart, decPart] = rands.toFixed(2).split('.');
  const intFormatted = intPart.replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
  return `R ${intFormatted}.${decPart}`;
}

export function ImportResult({ result, onDone }: ImportResultProps) {
  const duplicateLabel = result.skipped === 1 ? 'duplicate' : 'duplicates';
  const discrepancyDirection = result.discrepancy_cents > 0 ? 'over' : 'under';

  return (
    <div className="flex flex-col gap-4 py-2">
      <div className="flex flex-col gap-1">
        <p className="text-sm text-foreground">{result.added} transactions imported</p>
        <p className="text-sm text-muted-foreground">{result.skipped} {duplicateLabel} skipped</p>
      </div>

      <div className="flex flex-col gap-1.5">
        <div className="flex justify-between text-sm">
          <span className="text-muted-foreground">Opening balance:</span>
          <span className="font-mono font-semibold">{formatZAR(result.opening_balance_cents)}</span>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-muted-foreground">Closing balance:</span>
          <span className="font-mono font-semibold">{formatZAR(result.closing_balance_cents)}</span>
        </div>
        <div className="flex justify-between items-center text-sm">
          <span className="text-muted-foreground">Status:</span>
          {result.reconciled ? (
            <Badge className="bg-emerald-500 text-white border-transparent">Reconciled</Badge>
          ) : (
            <Badge className="bg-amber-500 text-white border-transparent">
              Discrepancy: {formatZAR(Math.abs(result.discrepancy_cents))} {discrepancyDirection}
            </Badge>
          )}
        </div>
      </div>

      {!result.reconciled && (
        <p className="text-sm text-muted-foreground">
          The imported totals do not match the statement closing balance. Your data has been saved. Check the statement manually if needed.
        </p>
      )}

      <Button onClick={onDone} className="mt-2">
        Back to Accounts
      </Button>
    </div>
  );
}
