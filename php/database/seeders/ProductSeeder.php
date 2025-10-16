<?php

namespace Database\Seeders;

use Illuminate\Database\Seeder;
use App\Models\Product;
use App\Models\Category;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Str;

class ProductSeeder extends Seeder
{
    public function run(): void
    {
        // ensure some categories exist (and get their ids)
        $categories = Category::factory()->count(5)->create();
        $categoryIds = $categories->pluck('id')->all();

        // prepare bulk insert for 1020 products (20 sample + 1000 for perf)
        $now = now();
        $rows = [];

        for ($i = 0; $i < 1020; $i++) {
            $rows[] = [
                'name' => 'Product ' . Str::random(8) . ' ' . $i,
                'description' => 'Sample product generated for seeding',
                'price' => mt_rand(100, 10000) / 100,
                'stock' => mt_rand(0, 500),
                'category_id' => $categoryIds[array_rand($categoryIds)],
                'created_at' => $now,
                'updated_at' => $now,
            ];
        }

        // Use chunked inserts for efficiency
        $chunks = array_chunk($rows, 500);
        foreach ($chunks as $chunk) {
            DB::table('products')->insert($chunk);
        }
    }
}
