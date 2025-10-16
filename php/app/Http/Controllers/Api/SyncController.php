<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Str;

class SyncController extends Controller
{
    public function sync(Request $request)
    {
        // Basic validation
        if (! $request->hasFile('file')) {
            return response()->json(['success' => false, 'error' => ['message' => 'CSV file is required']], 400);
        }

        $file = $request->file('file');
        if (! $file->isValid()) {
            return response()->json(['success' => false, 'error' => ['message' => 'Uploaded file is not valid']], 400);
        }

        // Prevent duplicate runs
        if (Cache::get('products_sync_in_progress')) {
            return response()->json(['success' => false, 'error' => ['message' => 'A sync is already in progress']], 429);
        }

        $syncId = 'sync_' . now()->format('Ymd_His') . '_' . Str::random(6);

        // Mark in-progress (short TTL in case of failures)
        Cache::put('products_sync_in_progress', $syncId, now()->addMinutes(10));

        try {
            // Forward file to Python processor
            $processorUrl = config('app.product_processor_url', env('PRODUCT_PROCESSOR_URL', 'http://127.0.0.1:8000/process'));

            // Stream the file to avoid loading into memory
            $response = Http::timeout(30)
                ->attach('file', fopen($file->getRealPath(), 'r'), $file->getClientOriginalName())
                ->post($processorUrl, []);

            if ($response->failed()) {
                throw new \Exception('Processor returned HTTP ' . $response->status());
            }

            $report = $response->json();

            // Apply updates: for each item in report.items, try to update or create product and assign category
            $updated = 0;
            $failedUpdates = 0;
            $flagged = $report['summary']['flagged_for_review'] ?? 0;

            foreach ($report['items'] ?? [] as $it) {
                $pname = $it['product'] ?? null;
                $catName = $it['category'] ?? null;
                if (! $pname || ! $catName) {
                    $failedUpdates++;
                    continue;
                }

                // find product by name
                $product = \App\Models\Product::where('name', $pname)->first();
                if (! $product) {
                    // create minimal product record
                    $product = \App\Models\Product::create([
                        'name' => $pname,
                        'description' => '',
                        'price' => 0,
                        'stock' => 0,
                    ]);
                }

                // find or create category
                $category = \App\Models\Category::firstOrCreate(['name' => $catName], ['slug' => \Illuminate\Support\Str::slug($catName)]);

                $product->category_id = $category->id;
                $product->save();
                $updated++;
            }

            // Bump products index cache version to invalidate caches
            Cache::put('products_index_version', Cache::get('products_index_version', 1) + 1);

            // Store last sync report briefly
            Cache::put('last_products_sync_report', $report, now()->addMinutes(60));

            return response()->json([
                'success' => true,
                'sync_id' => $syncId,
                'status' => 'completed',
                'report' => $report,
                'products_updated' => $updated,
                'products_failed' => $failedUpdates,
                'flagged_for_review' => $flagged,
            ], 200);

        } catch (\Exception $e) {
            // Store failure report
            $failure = ['product' => null, 'reason' => $e->getMessage(), 'fallback_used' => false];
            Cache::put('last_products_sync_report', ['error' => $failure], now()->addMinutes(60));

            return response()->json(['success' => false, 'sync_id' => $syncId, 'status' => 'failed', 'error' => $e->getMessage()], 500);
        } finally {
            Cache::forget('products_sync_in_progress');
        }
    }
}
