<script lang="ts">
	import { createEventDispatcher, onMount } from 'svelte';
	import type { Location } from '$lib/types';
	import { addToast } from '$lib/toasts';
	import MergeIcon from '~icons/mdi/merge';
	import CloseIcon from '~icons/mdi/close';
	import SearchIcon from '~icons/mdi/magnify';

	export let baseLocation: Location;

	const dispatch = createEventDispatcher();

	let modal: HTMLDialogElement;
	let allLocations: Location[] = [];
	let searchQuery = baseLocation.name;
	let selectedIds = new Set<string>();
	let loading = true;
	let merging = false;

	$: filtered = allLocations.filter(
		(l) =>
			l.id !== baseLocation.id &&
			l.name.toLowerCase().includes(searchQuery.toLowerCase())
	);

	onMount(async () => {
		modal = document.getElementById('my_modal_1') as HTMLDialogElement;
		modal?.showModal();
		await loadLocations();
	});

	async function loadLocations() {
		loading = true;
		try {
			const res = await fetch('/api/locations/all?include_collections=true');
			if (res.ok) {
				allLocations = await res.json();
			}
		} catch {}
		loading = false;
	}

	function toggle(id: string) {
		if (selectedIds.has(id)) {
			selectedIds.delete(id);
		} else {
			selectedIds.add(id);
		}
		selectedIds = selectedIds;
	}

	async function handleMerge() {
		if (selectedIds.size === 0 || merging) return;
		merging = true;
		try {
			const res = await fetch(`/api/locations/${baseLocation.id}/merge/`, {
				method: 'POST',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify({ location_ids: [...selectedIds] })
			});
			if (res.ok) {
				const data = await res.json();
				addToast(
					'success',
					`Merged ${data.merged_ids.length} location${data.merged_ids.length !== 1 ? 's' : ''} into ${baseLocation.name}`
				);
				dispatch('merged', { location: data.location, mergedIds: data.merged_ids });
				close();
				return;
			}
			const err = await res.json();
			addToast('error', err.error || 'Failed to merge locations');
		} catch {
			addToast('error', 'Failed to merge locations');
		}
		merging = false;
	}

	function close() {
		modal?.close();
		dispatch('close');
	}
</script>

<dialog id="my_modal_1" class="modal backdrop-blur-sm">
	<!-- svelte-ignore a11y-no-noninteractive-tabindex -->
	<!-- svelte-ignore a11y-no-noninteractive-element-interactions -->
	<div
		class="modal-box w-11/12 max-w-2xl bg-base-100 border border-base-300 shadow-2xl flex flex-col max-h-[85vh]"
		role="dialog"
		tabindex="0"
		on:keydown={(e) => e.key === 'Escape' && close()}
	>
		<!-- Header -->
		<div class="flex items-center justify-between mb-4">
			<div class="flex items-center gap-3">
				<div class="p-2 bg-warning/10 rounded-xl">
					<MergeIcon class="w-6 h-6 text-warning" />
				</div>
				<div>
					<h2 class="text-xl font-bold">Merge locations</h2>
					<p class="text-sm text-base-content/60">
						Merging into <span class="font-semibold">{baseLocation.name}</span>
					</p>
				</div>
			</div>
			<button class="btn btn-ghost btn-square btn-sm" on:click={close}>
				<CloseIcon class="w-5 h-5" />
			</button>
		</div>

		<!-- Warning -->
		<div role="alert" class="alert alert-warning mb-4">
			<span class="text-sm">
				Selected locations will be <strong>permanently deleted</strong>. Only
				<strong>{baseLocation.name}</strong>'s details are kept. Collection and itinerary
				references will be transferred automatically.
			</span>
		</div>

		<!-- Search -->
		<label class="input input-bordered flex items-center gap-2 mb-4">
			<SearchIcon class="w-4 h-4 opacity-50" />
			<input
				type="text"
				bind:value={searchQuery}
				placeholder="Search locations…"
				class="grow"
				autofocus
			/>
		</label>

		<!-- Location list -->
		<div class="flex-1 overflow-y-auto min-h-0 space-y-1 pr-1">
			{#if loading}
				<div class="flex justify-center py-10">
					<span class="loading loading-spinner loading-md"></span>
				</div>
			{:else if filtered.length === 0}
				<p class="text-center text-base-content/60 py-10">No locations match your search</p>
			{:else}
				{#each filtered as loc (loc.id)}
					<!-- svelte-ignore a11y-click-events-have-key-events -->
					<!-- svelte-ignore a11y-no-noninteractive-element-interactions -->
					<label
						class="flex items-center gap-3 p-3 rounded-lg cursor-pointer transition-colors hover:bg-base-200
							{selectedIds.has(loc.id) ? 'bg-warning/10 border border-warning/30' : 'border border-transparent'}"
						on:click|preventDefault={() => toggle(loc.id)}
					>
						<input
							type="checkbox"
							class="checkbox checkbox-warning"
							checked={selectedIds.has(loc.id)}
							on:change={() => toggle(loc.id)}
						/>
						<div class="flex-1 min-w-0">
							<p class="font-medium truncate">{loc.name}</p>
							{#if loc.location}
								<p class="text-xs text-base-content/60 truncate">{loc.location}</p>
							{/if}
						</div>
						{#if loc.is_visited}
							<span class="badge badge-success badge-sm shrink-0">Visited</span>
						{:else}
							<span class="badge badge-ghost badge-sm shrink-0">Planned</span>
						{/if}
					</label>
				{/each}
			{/if}
		</div>

		<!-- Actions -->
		<div class="flex items-center justify-between pt-4 mt-4 border-t border-base-300">
			<span class="text-sm text-base-content/60">
				{selectedIds.size} location{selectedIds.size !== 1 ? 's' : ''} selected
			</span>
			<div class="flex gap-2">
				<button class="btn btn-ghost btn-sm" on:click={close}>Cancel</button>
				<button
					class="btn btn-warning btn-sm gap-2"
					disabled={selectedIds.size === 0 || merging}
					on:click={handleMerge}
				>
					{#if merging}
						<span class="loading loading-spinner loading-xs"></span>
					{:else}
						<MergeIcon class="w-4 h-4" />
					{/if}
					Merge{selectedIds.size > 0 ? ` ${selectedIds.size}` : ''}
				</button>
			</div>
		</div>
	</div>
	<form method="dialog" class="modal-backdrop">
		<button on:click={close}>close</button>
	</form>
</dialog>
