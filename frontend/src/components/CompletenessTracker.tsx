import { useQuery } from '@tanstack/react-query';
import { getAccountGaps } from '@/api/accounts';
import { cn } from '@/lib/utils';

interface CompletenessTrackerProps {
  accountId: string;
  onGapClick: () => void;
}

export function CompletenessTracker({ accountId, onGapClick }: CompletenessTrackerProps) {
  const { data: gaps = [], isLoading } = useQuery({
    queryKey: ['accounts', accountId, 'gaps'],
    queryFn: () => getAccountGaps(accountId),
  });

  const currentYear = new Date().getFullYear();
  const months = Array.from({ length: 12 }, (_, i) => i);

  const getMonthStatus = (monthIndex: number) => {
    const monthStart = new Date(currentYear, monthIndex, 1);
    const monthEnd = new Date(currentYear, monthIndex + 1, 0);
    const now = new Date();

    if (monthStart > now) return 'future';

    // Check if any gap overlaps with this month
    const monthGaps = gaps.filter(gap => {
      const gapStart = new Date(gap.start_date);
      const gapEnd = new Date(gap.end_date);
      return gapStart <= monthEnd && gapEnd >= monthStart;
    });

    if (monthGaps.length === 0) return 'full';
    
    return 'gap';
  };

  if (isLoading) return <div className="h-4 w-full animate-pulse bg-muted rounded mt-4" />;

  return (
    <div className="flex gap-1 mt-4">
      {months.map(m => {
        const status = getMonthStatus(m);
        const monthName = new Date(currentYear, m).toLocaleString('default', { month: 'short' });
        const monthGaps = gaps.filter(gap => {
           const gapStart = new Date(gap.start_date);
           const gapEnd = new Date(gap.end_date);
           const monthStart = new Date(currentYear, m, 1);
           const monthEnd = new Date(currentYear, m + 1, 0);
           return gapStart <= monthEnd && gapEnd >= monthStart;
        });

        const tooltip = status === 'gap' 
          ? `Gaps in ${monthName}: ${monthGaps.map(g => `${g.start_date} to ${g.end_date}`).join(', ')}`
          : status === 'full' ? `${monthName}: Fully covered`
          : `${monthName}: Future month`;

        return (
          <div
            key={m}
            title={tooltip}
            onClick={status === 'gap' ? onGapClick : undefined}
            className={cn(
              "h-3 flex-1 rounded-sm transition-colors",
              status === 'full' && "bg-green-500",
              status === 'gap' && "bg-amber-500 cursor-pointer hover:bg-amber-600",
              status === 'future' && "bg-muted/30",
            )}
          />
        );
      })}
    </div>
  );
}
