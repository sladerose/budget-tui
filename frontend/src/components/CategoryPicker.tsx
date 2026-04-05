import { useState } from 'react';
import { Check, ChevronsUpDown, Loader2 } from 'lucide-react';
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from "@/components/ui/popover";
import {
  Command,
  CommandEmpty,
  CommandGroup,
  CommandInput,
  CommandItem,
  CommandList,
} from "@/components/ui/command";
import { buttonVariants } from '@/components/ui/button';
import { cn } from '@/lib/utils';

interface CategoryPickerProps {
  value: string;
  categories: { id: string; name: string }[];
  onChange: (value: string) => void;
  isLoading?: boolean;
}

export function CategoryPicker({ value, categories, onChange, isLoading }: CategoryPickerProps) {
  const [open, setOpen] = useState(false);
  const currentCategory = categories.find(c => c.id === value);

  return (
    <Popover open={open} onOpenChange={setOpen}>
      <PopoverTrigger
        disabled={isLoading}
        className={cn(
          buttonVariants({ variant: 'ghost' }),
          "h-8 w-[180px] justify-between px-2 font-normal hover:bg-muted"
        )}
      >
        <div className="flex items-center gap-2 truncate">
          {isLoading ? (
            <Loader2 className="h-3 w-3 animate-spin" />
          ) : null}
          <span className={cn("truncate", !currentCategory && "text-muted-foreground italic")}>
            {currentCategory ? currentCategory.name : "Uncategorised"}
          </span>
        </div>
        <ChevronsUpDown className="ml-2 h-3 w-3 shrink-0 opacity-50" />
      </PopoverTrigger>
      <PopoverContent className="w-[200px] p-0">
        <Command>
          <CommandInput placeholder="Search category..." />
          <CommandList>
            <CommandEmpty>No category found.</CommandEmpty>
            <CommandGroup>
              <CommandItem
                value="none"
                onSelect={() => {
                  onChange("none");
                  setOpen(false);
                }}
              >
                <Check
                  className={cn(
                    "mr-2 h-4 w-4",
                    !value ? "opacity-100" : "opacity-0"
                  )}
                />
                Uncategorised
              </CommandItem>
              {categories.map((category) => (
                <CommandItem
                  key={category.id}
                  value={category.name}
                  onSelect={() => {
                    onChange(category.id);
                    setOpen(false);
                  }}
                >
                  <Check
                    className={cn(
                      "mr-2 h-4 w-4",
                      value === category.id ? "opacity-100" : "opacity-0"
                    )}
                  />
                  {category.name}
                </CommandItem>
              ))}
            </CommandGroup>
          </CommandList>
        </Command>
      </PopoverContent>
    </Popover>
  );
}
