<?php

namespace App\Console\Commands;

use Illuminate\Console\Command;
use App\Models\Product;
use Illuminate\Support\Facades\DB;

class ProductsBenchmark extends Command
{
    protected $signature = 'products:benchmark {--per_page=10} {--runs=5}';

    protected $description = 'Benchmark the products listing query';

    public function handle(): int
    {
        $perPage = (int) $this->option('per_page');
        $runs = (int) $this->option('runs');

        $this->info("Running benchmark: per_page={$perPage}, runs={$runs}");

        $times = [];

        for ($i = 0; $i < $runs; $i++) {
            $start = microtime(true);

            // replicate controller query (minimal select)
            $query = Product::query()->select(['id', 'name', 'price'])->whereNull('deleted_at');
            $paginator = $query->orderBy('created_at', 'desc')->paginate($perPage);

            $elapsed = (microtime(true) - $start) * 1000; // ms
            $times[] = $elapsed;
            $this->line(sprintf("Run %d: %.2f ms", $i + 1, $elapsed));
        }

        $avg = array_sum($times) / count($times);
        $this->info(sprintf("Average: %.2f ms", $avg));

        return 0;
    }
}
