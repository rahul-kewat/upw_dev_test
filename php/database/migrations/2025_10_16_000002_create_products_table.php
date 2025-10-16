<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

class CreateProductsTable extends Migration
{
    public function up(): void
    {
        Schema::create('products', function (Blueprint $table) {
            $table->id();
            $table->string('name')->index();
            $table->text('description')->nullable();
            $table->decimal('price', 12, 2)->index();
            $table->integer('stock')->default(0)->index();
            $table->foreignId('category_id')->nullable()->constrained('categories')->nullOnDelete()->index();
            $table->softDeletes()->index();
            $table->timestamps();

            $table->index(['price', 'category_id']);
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('products');
    }
}
