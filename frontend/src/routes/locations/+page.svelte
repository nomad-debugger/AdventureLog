<script lang="ts">
	import { afterNavigate, goto } from '$app/navigation';
	import { page } from '$app/stores';
	import LocationCard from '$lib/components/cards/LocationCard.svelte';
	import CategoryFilterDropdown from '$lib/components/CategoryFilterDropdown.svelte';
	import CategoryModal from '$lib/components/CategoryModal.svelte';
	import type { Location, Country, City } from '$lib/types';
	import { onMount, tick } from 'svelte';
	import { t } from 'svelte-i18n';

	import Plus from '~icons/mdi/plus';
	import Filter from '~icons/mdi/filter-variant';
	import Sort from '~icons/mdi/sort';
	import MapMarker from '~icons/mdi/map-marker';
	import Eye from '~icons/mdi/eye';
	import Calendar from '~icons/mdi/calendar';
	import Tag from '~icons/mdi/tag';
	import Compass from '~icons/mdi/compass';
	import NewLocationModal from '$lib/components/locations/LocationModal.svelte';
	import MergeLocationsModal from '$lib/components/MergeLocationsModal.svelte';

	export let data: any;

	let adventures: Location[] = data.props.adventures || [];
	let countries: Country[] = data.props.countries || [];
	let selectedCountries: string[] = $page.url.searchParams.getAll('country_code');
	let countrySearch: string = '';
	$: filteredCountries = countrySearch.trim()
		? countries.filter((c) => c.name.toLowerCase().includes(countrySearch.toLowerCase()))
		: countries;

	let cities: City[] = data.props.cities || [];
	let selectedCities: string[] = $page.url.searchParams.getAll('city_id');
	let citySearch: string = '';
	$: filteredCities = citySearch.trim()
		? cities.filter((c) => c.name.toLowerCase().includes(citySearch.toLowerCase()))
		: cities;

	let currentSort = {
		order_by: '',
		order: '',
		visited: true,
		planned: true,
		includeCollections: true,
		is_visited: 'all'
	};

	let locationBeingUpdated: Location | undefined = undefined;

	// Sync the locationBeingUpdated with the adventures array
	$: {
		if (locationBeingUpdated && locationBeingUpdated.id) {
			const index = adventures.findIndex((adventure) => adventure.id === locationBeingUpdated?.id);

			if (index !== -1) {
				adventures[index] = { ...locationBeingUpdated };
				adventures = adventures; // Trigger reactivity
			} else {
				adventures = [{ ...locationBeingUpdated }, ...adventures];
				data.props.adventures = adventures; // Update data.props.adventures as well
			}
		}
	}

	let resultsPerPage: number = 25;
	let count = data.props.count || 0;
	let totalPages = Math.ceil(count / resultsPerPage);
	let currentPage: number = 1;

	let is_category_modal_open: boolean = false;
	let typeString: string = '';
	let adventureToEdit: Location | null = null;
	let isLocationModalOpen: boolean = false;
	let sidebarOpen = false;
	let isMergeModalOpen = false;
	let locationToMerge: Location | null = null;

	function syncTypesFromUrl() {
		if (typeof window === 'undefined') {
			return;
		}

		let url = new URL(window.location.href);
		typeString = url.searchParams.get('types') || '';
	}

	onMount(() => {
		syncTypesFromUrl();
	});

	afterNavigate(() => {
		syncTypesFromUrl();
	});

	function doApplyFilters() {
		if (typeof window === 'undefined') {
			return;
		}

		const form = document.getElementById('location-filters-form') as HTMLFormElement | null;
		if (!form) {
			return;
		}

		const formData = new FormData(form);
		const url = new URL(window.location.href);
		url.search = '';

		for (const [key, value] of formData.entries()) {
			if (value !== '') {
				url.searchParams.append(key, value.toString());
			}
		}

		if (!url.searchParams.get('types')) {
			url.searchParams.delete('types');
		}

		url.searchParams.delete('page');
		goto(url.toString(), { invalidateAll: true, replaceState: true });
	}

	async function onCategoryChange() {
		await tick();
		doApplyFilters();
	}

	$: {
		let url = new URL($page.url);
		let page = url.searchParams.get('page');
		if (page) {
			currentPage = parseInt(page);
		}
	}

	$: {
		if (data.props.adventures) {
			adventures = data.props.adventures;
		}
		if (data.props.count) {
			count = data.props.count;
			totalPages = Math.ceil(count / resultsPerPage);
		}
	}

	$: {
		let url = new URL($page.url);
		currentSort.order_by = url.searchParams.get('order_by') || 'updated_at';
		currentSort.order = url.searchParams.get('order_direction') || 'asc';

		if (url.searchParams.get('planned') === 'on') {
			currentSort.planned = true;
		} else {
			currentSort.planned = false;
		}
		if (url.searchParams.get('visited') === 'on') {
			currentSort.visited = true;
		} else {
			currentSort.visited = false;
		}
		if (url.searchParams.get('include_collections') === 'true') {
			currentSort.includeCollections = true;
		} else if (url.searchParams.get('include_collections') === 'false') {
			currentSort.includeCollections = false;
		} else {
			// Default to true when no parameter is present (first visit)
			currentSort.includeCollections = true;
		}

		if (!currentSort.visited && !currentSort.planned) {
			currentSort.visited = true;
			currentSort.planned = true;
		}

		if (url.searchParams.get('is_visited')) {
			currentSort.is_visited = url.searchParams.get('is_visited') || 'all';
		}
	}

	function handleChangePage(pageNumber: number) {
		currentPage = pageNumber;
		let url = new URL(window.location.href);
		url.searchParams.set('page', pageNumber.toString());
		adventures = [];
		adventures = data.props.adventures;
		goto(url.toString(), { invalidateAll: true, replaceState: true });
	}

	function deleteAdventure(event: CustomEvent<string>) {
		adventures = adventures.filter((adventure) => adventure.id !== event.detail);
	}

	function editAdventure(event: CustomEvent<Location>) {
		adventureToEdit = event.detail;
		isLocationModalOpen = true;
	}

	function handleMerge(event: CustomEvent<Location>) {
		locationToMerge = event.detail;
		isMergeModalOpen = true;
	}

	function handleMerged(event: CustomEvent<{ location: Location; mergedIds: string[] }>) {
		const { location, mergedIds } = event.detail;
		adventures = adventures
			.filter((a) => !mergedIds.includes(a.id))
			.map((a) => (a.id === location.id ? location : a));
		isMergeModalOpen = false;
		locationToMerge = null;
	}

	function toggleSidebar() {
		sidebarOpen = !sidebarOpen;
	}

	function getVisitedCount() {
		return adventures.filter((a) => a.is_visited).length;
	}

	function getPlannedCount() {
		return adventures.filter((a) => !a.is_visited).length;
	}
</script>

<svelte:head>
	<title>{$t('locations.locations')}</title>
	<meta name="description" content="View your completed and planned adventures." />
</svelte:head>

{#if isLocationModalOpen}
	<NewLocationModal
		on:close={() => (isLocationModalOpen = false)}
		user={data.user}
		locationToEdit={adventureToEdit}
		bind:location={locationBeingUpdated}
	/>
{/if}

{#if is_category_modal_open}
	<CategoryModal on:close={() => (is_category_modal_open = false)} />
{/if}

{#if isMergeModalOpen && locationToMerge}
	<MergeLocationsModal
		baseLocation={locationToMerge}
		on:merged={handleMerged}
		on:close={() => { isMergeModalOpen = false; locationToMerge = null; }}
	/>
{/if}

<div class="min-h-screen bg-gradient-to-br from-base-200 via-base-100 to-base-200">
	<div class="drawer lg:drawer-open">
		<input id="my-drawer" type="checkbox" class="drawer-toggle" bind:checked={sidebarOpen} />

		<div class="drawer-content">
			<!-- Header Section -->
			<div class="sticky top-0 z-30 bg-base-100/80 backdrop-blur-lg border-b border-base-300">
				<div class="container mx-auto px-6 py-4">
					<div class="flex items-center justify-between">
						<div class="flex items-center gap-4">
							<button class="btn btn-ghost btn-square lg:hidden" on:click={toggleSidebar}>
								<Filter class="w-5 h-5" />
							</button>
							<div class="flex items-center gap-3">
								<div class="p-2 bg-primary/10 rounded-xl">
									<Compass class="w-8 h-8 text-primary" />
								</div>
								<div>
									<h1 class="text-3xl font-bold bg-clip-text text-primary">
										{$t('locations.my_locations')}
									</h1>
									<p class="text-sm text-base-content/60">
										{count}
										{$t('locations.locations')} • {getVisitedCount()}
										{$t('adventures.visited')} • {getPlannedCount()}
										{$t('adventures.planned')}
									</p>
								</div>
							</div>
						</div>

						<!-- Quick Stats -->
						<div class="hidden md:flex items-center gap-3">
							<div class="stats stats-horizontal bg-base-200/50 border border-base-300/50">
								<div class="stat py-2 px-4">
									<div class="stat-figure text-primary">
										<Eye class="w-5 h-5" />
									</div>
									<div class="stat-title text-xs">{$t('adventures.visited')}</div>
									<div class="stat-value text-lg">{getVisitedCount()}</div>
								</div>
								<div class="stat py-2 px-4">
									<div class="stat-figure text-secondary">
										<Calendar class="w-5 h-5" />
									</div>
									<div class="stat-title text-xs">{$t('adventures.planned')}</div>
									<div class="stat-value text-lg">{getPlannedCount()}</div>
								</div>
							</div>
						</div>
					</div>
				</div>
			</div>

			<!-- Main Content -->
			<div class="container mx-auto px-6 py-8">
				{#if adventures.length === 0}
					<div class="flex flex-col items-center justify-center py-16">
						<div class="p-6 bg-base-200/50 rounded-2xl mb-6">
							<Compass class="w-16 h-16 text-base-content/30" />
						</div>
						<h3 class="text-xl font-semibold text-base-content/70 mb-2">
							{$t('adventures.no_locations_found')}
						</h3>
						<p class="text-base-content/50 text-center max-w-md">
							{$t('adventures.no_adventures_message')}
						</p>
						<button
							class="btn btn-primary btn-wide mt-6 gap-2"
							on:click={() => {
								adventureToEdit = null;
								isLocationModalOpen = true;
							}}
						>
							<Plus class="w-5 h-5" />
							{$t('adventures.create_location')}
						</button>
					</div>
				{:else}
					<!-- Adventures Grid -->
					<div
						class="grid grid-cols-1 sm:grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-4 gap-6"
					>
						{#each adventures as adventure}
							<LocationCard
								user={data.user}
								{adventure}
								on:delete={deleteAdventure}
								on:edit={editAdventure}
								on:merge={handleMerge}
								on:duplicate={(e) => {
									// Add the new location to the beginning of the list
									adventures = [e.detail, ...adventures];
								}}
							/>
						{/each}
					</div>

					<!-- Pagination -->
					{#if totalPages > 1}
						<div class="flex justify-center mt-12">
							<div class="join bg-base-100 shadow-lg rounded-2xl p-2">
								{#each Array.from({ length: totalPages }, (_, i) => i + 1) as page}
									<button
										class="join-item btn btn-sm {currentPage === page
											? 'btn-primary'
											: 'btn-ghost'}"
										on:click={() => handleChangePage(page)}
									>
										{page}
									</button>
								{/each}
							</div>
						</div>
					{/if}
				{/if}
			</div>
		</div>

		<!-- Sidebar -->
		<div class="drawer-side z-30">
			<label for="my-drawer" class="drawer-overlay"></label>
			<div class="w-80 min-h-full bg-base-100 shadow-2xl">
				<div class="p-6">
					<!-- Sidebar Header -->
					<div class="flex items-center gap-3 mb-8">
						<div class="p-2 bg-primary/10 rounded-lg">
							<Filter class="w-6 h-6 text-primary" />
						</div>
						<h2 class="text-xl font-bold">{$t('adventures.filters_and_sort')}</h2>
					</div>

					<!-- Filters Form -->
					<form
						id="location-filters-form"
						on:submit|preventDefault={doApplyFilters}
						class="space-y-6"
					>
						<input type="hidden" name="types" value={typeString} />
						<!-- Category Filter -->
						<div class="card bg-base-200/50 p-4">
							<h3 class="font-semibold text-lg mb-4 flex items-center gap-2">
								<Tag class="w-5 h-5" />
								Categories
							</h3>
							<CategoryFilterDropdown bind:types={typeString} on:change={onCategoryChange} />
							<button
								type="button"
								on:click={() => (is_category_modal_open = true)}
								class="btn btn-outline btn-sm w-full mt-3 gap-2"
							>
								<Tag class="w-4 h-4" />
								{$t('categories.manage_categories')}
							</button>
						</div>

						<!-- Country Filter -->
						{#if countries.length > 0}
							<div class="card bg-base-200/50 p-4">
								<h3 class="font-semibold text-lg mb-4 flex items-center gap-2 capitalize">
									<MapMarker class="w-5 h-5" />
									{$t('adventures.country')}
								</h3>
								<input
									type="text"
									class="input input-bordered input-sm w-full mb-2"
									placeholder="Search..."
									autocomplete="off"
									bind:value={countrySearch}
								/>
								<div class="space-y-1 max-h-56 overflow-y-auto">
									{#each filteredCountries as country}
										<label class="label cursor-pointer justify-start gap-2 p-1 rounded-lg hover:bg-base-300/50">
											<input
												type="checkbox"
												name="country_code"
												value={country.country_code}
												class="checkbox checkbox-primary checkbox-sm"
												checked={selectedCountries.includes(country.country_code)}
												on:change={(e) => {
													if (e.currentTarget.checked) {
														selectedCountries = [...selectedCountries, country.country_code];
													} else {
														selectedCountries = selectedCountries.filter((c) => c !== country.country_code);
													}
													countrySearch = '';
													doApplyFilters();
												}}
											/>
											<span class="label-text text-sm">{country.name}</span>
										</label>
									{/each}
									{#if filteredCountries.length === 0}
										<p class="text-sm text-base-content/50 px-1">{$t('adventures.no_results')}</p>
									{/if}
								</div>
							</div>
						{/if}

						<!-- City Filter -->
						{#if cities.length > 0}
							<div class="card bg-base-200/50 p-4">
								<h3 class="font-semibold text-lg mb-4 flex items-center gap-2 capitalize">
									<MapMarker class="w-5 h-5" />
									{$t('adventures.city')}
								</h3>
								<input
									type="text"
									class="input input-bordered input-sm w-full mb-2"
									placeholder="Search..."
									autocomplete="off"
									bind:value={citySearch}
								/>
								<div class="space-y-1 max-h-56 overflow-y-auto">
									{#each filteredCities as city}
										<label class="label cursor-pointer justify-start gap-2 p-1 rounded-lg hover:bg-base-300/50">
											<input
												type="checkbox"
												name="city_id"
												value={city.id}
												class="checkbox checkbox-primary checkbox-sm"
												checked={selectedCities.includes(city.id)}
												on:change={(e) => {
													if (e.currentTarget.checked) {
														selectedCities = [...selectedCities, city.id];
													} else {
														selectedCities = selectedCities.filter((c) => c !== city.id);
													}
													citySearch = '';
													doApplyFilters();
												}}
											/>
											<span class="label-text text-sm">{city.name}</span>
										</label>
									{/each}
									{#if filteredCities.length === 0}
										<p class="text-sm text-base-content/50 px-1">{$t('adventures.no_results')}</p>
									{/if}
								</div>
							</div>
						{/if}

						<!-- Sort Options -->
						<div class="card bg-base-200/50 p-4">
							<h3 class="font-semibold text-lg mb-4 flex items-center gap-2">
								<Sort class="w-5 h-5" />
								{$t('adventures.sort')}
							</h3>

							<div class="space-y-4">
								<div>
									<!-- svelte-ignore a11y-label-has-associated-control -->
									<label class="label">
										<span class="label-text font-medium">{$t('adventures.order_direction')}</span>
									</label>
									<div class="join w-full">
										<input
											class="join-item btn btn-sm flex-1"
											type="radio"
											name="order_direction"
											id="asc"
											value="asc"
											aria-label={$t('adventures.ascending')}
											checked={currentSort.order === 'asc'}
											on:change={doApplyFilters}
										/>
										<input
											class="join-item btn btn-sm flex-1"
											type="radio"
											name="order_direction"
											id="desc"
											value="desc"
											aria-label={$t('adventures.descending')}
											checked={currentSort.order === 'desc'}
											on:change={doApplyFilters}
										/>
									</div>
								</div>

								<div>
									<!-- svelte-ignore a11y-label-has-associated-control -->
									<label class="label">
										<span class="label-text font-medium">{$t('adventures.order_by')}</span>
									</label>
									<div class="grid grid-cols-2 gap-2">
										<label
											class="label cursor-pointer justify-start gap-2 p-2 rounded-lg hover:bg-base-300/50"
										>
											<input
												type="radio"
												name="order_by"
												value="updated_at"
												class="radio radio-primary radio-sm"
												checked={currentSort.order_by === 'updated_at'}
												on:change={doApplyFilters}
											/>
											<span class="label-text text-sm">{$t('adventures.updated')}</span>
										</label>
										<label
											class="label cursor-pointer justify-start gap-2 p-2 rounded-lg hover:bg-base-300/50"
										>
											<input
												type="radio"
												name="order_by"
												value="name"
												class="radio radio-primary radio-sm"
												checked={currentSort.order_by === 'name'}
												on:change={doApplyFilters}
											/>
											<span class="label-text text-sm">{$t('adventures.name')}</span>
										</label>
										<label
											class="label cursor-pointer justify-start gap-2 p-2 rounded-lg hover:bg-base-300/50"
										>
											<input
												type="radio"
												name="order_by"
												value="date"
												class="radio radio-primary radio-sm"
												checked={currentSort.order_by === 'date'}
												on:change={doApplyFilters}
											/>
											<span class="label-text text-sm">{$t('adventures.date')}</span>
										</label>
										<label
											class="label cursor-pointer justify-start gap-2 p-2 rounded-lg hover:bg-base-300/50"
										>
											<input
												type="radio"
												name="order_by"
												value="rating"
												class="radio radio-primary radio-sm"
												checked={currentSort.order_by === 'rating'}
												on:change={doApplyFilters}
											/>
											<span class="label-text text-sm">{$t('adventures.rating')}</span>
										</label>
									</div>
								</div>
							</div>
						</div>

						<!-- Visit Status Filter -->
						<div class="card bg-base-200/50 p-4">
							<h3 class="font-semibold text-lg mb-4 flex items-center gap-2">
								<Eye class="w-5 h-5" />
								{$t('adventures.visited')}
							</h3>
							<div class="join w-full">
								<input
									class="join-item btn btn-sm flex-1"
									type="radio"
									name="is_visited"
									id="all"
									value="all"
									aria-label={$t('adventures.all')}
									checked={currentSort.is_visited === 'all'}
									on:change={doApplyFilters}
								/>
								<input
									class="join-item btn btn-sm flex-1"
									type="radio"
									name="is_visited"
									id="true"
									value="true"
									aria-label={$t('adventures.visited')}
									checked={currentSort.is_visited === 'true'}
									on:change={doApplyFilters}
								/>
								<input
									class="join-item btn btn-sm flex-1"
									type="radio"
									name="is_visited"
									id="false"
									value="false"
									aria-label={$t('adventures.not_visited')}
									checked={currentSort.is_visited === 'false'}
									on:change={doApplyFilters}
								/>
							</div>
						</div>

						<!-- Sources Filter -->
						<div class="card bg-base-200/50 p-4">
							<h3 class="font-semibold text-lg mb-4 flex items-center gap-2">
								<MapMarker class="w-5 h-5" />
								{$t('adventures.sources')}
							</h3>
							<label class="label cursor-pointer justify-start gap-3">
								<input
									type="checkbox"
									name="include_collections"
									id="include_collections"
									class="checkbox checkbox-primary"
									checked={currentSort.includeCollections}
									on:change={(e) => {
										const target = e.currentTarget;
										currentSort.includeCollections = target.checked;
										// Immediately update the URL to reflect the change
										let url = new URL(window.location.href);
										if (target.checked) {
											url.searchParams.set('include_collections', 'true');
										} else {
											url.searchParams.set('include_collections', 'false');
										}
										goto(url.toString(), { invalidateAll: true, replaceState: true });
									}}
								/>
								<span class="label-text">{$t('adventures.collection_locations')}</span>
							</label>
						</div>

					</form>
				</div>
			</div>
		</div>
	</div>

	<!-- Floating Action Button -->
	<div class="fixed bottom-6 right-6 z-[999]">
		<div class="dropdown dropdown-top dropdown-end">
			<div
				tabindex="0"
				role="button"
				class="btn btn-primary btn-circle w-16 h-16 shadow-2xl hover:shadow-primary/25 transition-all duration-200"
			>
				<Plus class="w-8 h-8" />
			</div>
			<ul
				tabindex="-1"
				class="dropdown-content z-[40] menu p-4 shadow-2xl bg-base-100 rounded-2xl w-64 border border-base-300"
			>
				<div class="text-center mb-4">
					<h3 class="font-bold text-lg">{$t('adventures.create_new')}</h3>
				</div>
				<button
					class="btn btn-primary gap-2 w-full"
					on:click={() => {
						isLocationModalOpen = true;
						adventureToEdit = null;
					}}
				>
					<Compass class="w-5 h-5" />
					{$t('locations.location')}
				</button>
			</ul>
		</div>
	</div>
</div>
