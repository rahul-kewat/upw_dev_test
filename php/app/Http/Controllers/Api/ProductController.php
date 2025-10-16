<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use Illuminate\Http\Request;
use App\Models\Product;
use App\Models\Category;
use App\Http\Requests\StoreProductRequest;
use App\Http\Requests\UpdateProductRequest;
use Illuminate\Support\Facades\Cache;

class ProductController extends Controller
{
    public function index(Request $request)
    {
        $perPage = (int) $request->query('per_page', 10);
        $perPage = max(1, min(100, $perPage));

    // Select only needed columns to reduce payload and indexing usage
    $query = Product::query()->select(['id', 'name', 'description', 'price', 'stock', 'category_id', 'created_at'])->with('category')->whereNull('deleted_at');

        // Search
        if ($search = $request->query('search')) {
            $query->where('name', 'like', '%' . $search . '%');
        }

        // Filter by category
        if ($category = $request->query('category')) {
            $query->whereHas('category', function ($q) use ($category) {
                $q->where('name', $category)->orWhere('id', $category);
            });
        }

        // Price range
        if ($min = $request->query('price_min')) {
            $query->where('price', '>=', (float) $min);
        }
        if ($max = $request->query('price_max')) {
            $query->where('price', '<=', (float) $max);
        }

        // Sorting
        $allowedSorts = ['name', 'price', 'created_at'];
        $sortBy = $request->query('sort_by', 'created_at');
        if (! in_array($sortBy, $allowedSorts)) {
            $sortBy = 'created_at';
        }
        $sortDir = strtolower($request->query('sort_dir', 'desc')) === 'asc' ? 'asc' : 'desc';

    $version = Cache::get('products_index_version', 1);
    $cacheKey = 'products_index_v' . $version . '_' . md5($sortBy . '|' . $sortDir . '|' . $perPage . '|' . ($request->getQueryString() ?? ''));

        // allow bypassing cache with cache=false
        if ($request->query('cache') !== 'false') {
            $cached = Cache::get($cacheKey);
            if ($cached) {
                return response()->json(['success' => true, 'data' => $cached], 200);
            }
        }

        $paginator = $query->orderBy($sortBy, $sortDir)->paginate($perPage);

        // Convert items to arrays to avoid serializing Eloquent models into cache
        $payload = [
            'current_page' => $paginator->currentPage(),
            'per_page' => $paginator->perPage(),
            'total' => $paginator->total(),
            'last_page' => $paginator->lastPage(),
            'data' => $paginator->getCollection()->map(function ($item) {
                return [
                    'id' => $item->id,
                    'name' => $item->name,
                    'description' => $item->description,
                    'price' => (float) $item->price,
                    'stock' => (int) $item->stock,
                    'category' => $item->category ? ['id' => $item->category->id, 'name' => $item->category->name] : null,
                    'created_at' => $item->created_at->toDateTimeString(),
                ];
            })->all(),
        ];

        if ($request->query('cache') !== 'false') {
            // Cache product list for 5 minutes
            Cache::put($cacheKey, $payload, now()->addSeconds(300));
        }

        return response()->json(['success' => true, 'data' => $payload], 200);
    }

    public function show($id)
    {
        $product = Product::with('category')->find($id);
        if (! $product || $product->deleted_at) {
            return response()->json(['success' => false, 'error' => ['code' => 'NOT_FOUND', 'message' => 'Product not found']], 404);
        }
        return response()->json(['success' => true, 'data' => $product], 200);
    }

    public function store(StoreProductRequest $request)
    {
        $data = $request->validated();

        $product = Product::create($data);

        // bump products index cache version so lists are invalidated
        Cache::put('products_index_version', Cache::get('products_index_version', 1) + 1);

        return response()->json(['success' => true, 'data' => $product], 201);
    }

    public function update(UpdateProductRequest $request, $id)
    {
        $product = Product::find($id);
        if (! $product || $product->deleted_at) {
            return response()->json(['success' => false, 'error' => ['code' => 'NOT_FOUND', 'message' => 'Product not found']], 404);
        }

        $product->update($request->validated());

        Cache::put('products_index_version', Cache::get('products_index_version', 1) + 1);

        return response()->json(['success' => true, 'data' => $product], 200);
    }

    public function destroy($id)
    {
        $product = Product::find($id);
        if (! $product || $product->deleted_at) {
            return response()->json(['success' => false, 'error' => ['code' => 'NOT_FOUND', 'message' => 'Product not found']], 404);
        }

        $product->delete();

        Cache::put('products_index_version', Cache::get('products_index_version', 1) + 1);

        return response()->json(['success' => true], 200);
    }
}
