<script>
 import * as m from '$lib/paraglide/messages.js';
 import {
  ArrowUpRight, ArrowRight, Search, BriefcaseBusiness, Users,
  MessageCircle, Star, ShieldCheck, MapPin, ChevronDown,
  Wrench, Zap, Paintbrush, Construction, Trees, Sparkles,
  Monitor, Hammer, House
 } from '@lucide/svelte';

 let { data } = $props();

 const categoryTranslations = {
  sanitaer: {
   name: m.landing_sanitaer_name(),
   description: m.landing_sanitaer_description(),
   examples: [m.landing_sanitaer_example1(), m.landing_sanitaer_example2(), m.landing_sanitaer_example3()]
  },
  elektrotechnik: {
   name: m.landing_elektrotechnik_name(),
   description: m.landing_elektrotechnik_description(),
   examples: [m.landing_elektrotechnik_example1(), m.landing_elektrotechnik_example2(), m.landing_elektrotechnik_example3()]
  },
  malerarbeiten: {
   name: m.landing_malerarbeiten_name(),
   description: m.landing_malerarbeiten_description(),
   examples: [m.landing_malerarbeiten_example1(), m.landing_malerarbeiten_example2(), m.landing_malerarbeiten_example3()]
  },
  bau: {
   name: m.landing_bau_name(),
   description: m.landing_bau_description(),
   examples: [m.landing_bau_example1(), m.landing_bau_example2(), m.landing_bau_example3()]
  },
  holzarbeiten: {
   name: m.landing_holzarbeiten_name(),
   description: m.landing_holzarbeiten_description(),
   examples: [m.landing_holzarbeiten_example1(), m.landing_holzarbeiten_example2(), m.landing_holzarbeiten_example3()]
  },
  garten: {
   name: m.landing_garten_name(),
   description: m.landing_garten_description(),
   examples: [m.landing_garten_example1(), m.landing_garten_example2(), m.landing_garten_example3()]
  },
  reinigung: {
   name: m.landing_reinigung_name(),
   description: m.landing_reinigung_description(),
   examples: [m.landing_reinigung_example1(), m.landing_reinigung_example2(), m.landing_reinigung_example3()]
  },
  design: {
   name: m.landing_design_name(),
   description: m.landing_design_description(),
   examples: [m.landing_design_example1(), m.landing_design_example2(), m.landing_design_example3()]
  },
  digital: {
   name: m.landing_digital_name(),
   description: m.landing_digital_description(),
   examples: [m.landing_digital_example1(), m.landing_digital_example2(), m.landing_digital_example3()]
  }
 };

 let categories = $derived(
  data.categories.map(category => ({
   ...category,
   ...categoryTranslations[category.slug]
  }))
 );

 const categoryIcons = [
  Wrench, Zap, Paintbrush, Construction, Hammer,
  Trees, Sparkles, Paintbrush, Monitor
 ];

 const categoryImages = [
  'https://images.unsplash.com/photo-1607472586893-edb57bdc0e39?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1621905251189-08b45d6a269e?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1562259949-e8e7689d7828?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1503387762-592deb58ef4e?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1601058268499-e5266a7c8b47?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1416879595882-3373a0480b5b?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1581578731548-c64695cc6952?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1541961017774-22349e4a1262?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1498050108023-c5249f4df085?auto=format&fit=crop&w=900&q=80'
 ];

 let openFaq = $state(null);
 let searchQuery = $state('');

 let faqs = $derived([
  { question: m.landing_faq1_question(), answer: m.landing_faq1_answer() },
  { question: m.landing_faq2_question(), answer: m.landing_faq2_answer() },
  { question: m.landing_faq3_question(), answer: m.landing_faq3_answer() },
  { question: m.landing_faq4_question(), answer: m.landing_faq4_answer() },
  { question: m.landing_faq5_question(), answer: m.landing_faq5_answer() },
  { question: m.landing_faq6_question(), answer: m.landing_faq6_answer() },
  { question: m.landing_faq7_question(), answer: m.landing_faq7_answer() }
 ]);
</script>

<svelte:head>
 <title>{m.landing_seo_title()}</title>
 <meta name="description" content={m.landing_seo_description()} />
 <meta name="keywords" content={m.landing_seo_keywords()} />
 <meta name="robots" content="index, follow" />
 <meta property="og:title" content={m.landing_seo_title()} />
 <meta property="og:description" content={m.landing_seo_description()} />
 <meta property="og:type" content="website" />
</svelte:head>

<div class="nextjob-landing overflow-hidden bg-[#F5F1EE] text-[#2A2E38]">

 <!-- HERO -->
 <section class="relative isolate overflow-hidden bg-[#F5F1EE] px-5 pb-20 pt-16 sm:px-8 md:px-[7%] md:pb-28 md:pt-24">
  <div class="absolute right-0 top-0 -z-10 h-full w-[35%] bg-[#E9EDE7]"></div>
  <div class="absolute right-[8%] top-12 -z-10 h-32 w-32 border border-[#A8B79E] md:h-48 md:w-48"></div>

  <div class="mx-auto grid max-w-[1440px] items-center gap-14 lg:grid-cols-[1.08fr_0.92fr] lg:gap-10">
   <div class="relative z-10">

    <h1 class="max-w-[800px] text-5xl font-extrabold leading-[1.02] tracking-[-3px] sm:text-6xl md:text-7xl lg:text-[82px]">
     {m.home_hero_title1()}
     <span class="block text-[#62AA97]">{m.landing_hero_right()}</span>
     <span class="block">{m.landing_hero_people()}</span>
    </h1>


    <!-- Search bar -->
    <form
        action="/jobs"
        method="GET"
        class="mt-10 flex max-w-[720px] flex-col gap-2 border border-[#DCE3DC] bg-white p-2 shadow-[0_12px_35px_rgba(42,46,56,0.10)] transition focus-within:border-[#62AA97] sm:flex-row"
        >
        <div class="flex min-w-0 flex-1 items-center gap-4 px-4">
        <div class="flex h-12 w-12 shrink-0 items-center justify-center bg-[#E9EDE7] text-[#527362]">
        <Search size={24}/>
        </div>

        <input
        name="q"
        bind:value={searchQuery}
        type="search"
        placeholder="Elektriker, Maler, Gartenarbeit ..."
        aria-label="Lokale Dienstleistungen suchen"
        class="w-full border-0 bg-transparent py-4 text-lg text-[#2A2E38] outline-none placeholder:text-[#999DA2] focus:ring-0"
        />
        </div>

        <button
        type="submit"
        class="inline-flex min-h-[62px] items-center justify-center gap-3 bg-[#62AA97] px-9 py-4 text-lg font-bold text-white transition hover:bg-[#527362]"
        >
        {m.search_discover_jobs()}
        <ArrowRight size={21}/>
        </button>
    </form>

    <!-- Popular searches -->
    <div class="mt-6 flex flex-wrap items-center gap-3 text-sm">
     <span class="mr-1 font-bold uppercase tracking-[1.5px] text-[#777982]">Popular:</span>
     {#each ['Elektriker','Sanitär','Maler','Gartenarbeit'] as term}
      <a href={`/jobs?q=${encodeURIComponent(term)}`} class="border border-[#D6DCD4] bg-white px-4 py-3 text-sm font-semibold text-[#5C6D62] transition hover:border-[#62AA97] hover:bg-[#E7ECE5]">
       {term}
      </a>
     {/each}
    </div>

    <div class="mt-12 flex flex-wrap items-center gap-x-9 gap-y-4 border-t border-[#2A2E38]/15 pt-7">
     <div class="flex items-center gap-3 text-base font-semibold text-[#5D626B]">
      <MapPin size={21} class="text-[#62AA97]"/> {m.landing_local_tagline()}
     </div>
     <div class="flex items-center gap-3 text-base font-semibold text-[#5D626B]">
      <ShieldCheck size={21} class="text-[#62AA97]"/> {m.landing_connect_people()}
     </div>
    </div>
   </div>

   <!-- Hero images -->
   <div class="relative mx-auto w-full max-w-[650px] pb-12 pl-4 pt-4 lg:ml-auto">
    <div class="grid grid-cols-[1.1fr_0.9fr] gap-3">
     <div class="relative row-span-2 min-h-[420px] overflow-hidden bg-[#D8DED6] md:min-h-[540px]">
      <img src="https://images.unsplash.com/photo-1504307651254-35680f356dfd?auto=format&fit=crop&w=1000&q=85" alt="Handwerker bei lokaler Arbeit" class="absolute inset-0 h-full w-full object-cover"/>
      <div class="absolute inset-0 bg-gradient-to-t from-[#202A2F]/75 via-transparent to-transparent"></div>
      <div class="absolute bottom-7 left-6 right-6 text-white">
       <span class="mb-3 block text-xs font-bold uppercase tracking-[2px] text-[#A8B79E]">NEXTJOB / SHKODËR</span>
       <p class="mb-0 max-w-[280px] text-3xl font-bold leading-tight md:text-4xl">{m.landing_local_services()}</p>
      </div>
     </div>

     <div class="relative min-h-[205px] overflow-hidden bg-[#DDE5DF] md:min-h-[260px]">
      <img src="https://images.unsplash.com/photo-1621905251189-08b45d6a269e?auto=format&fit=crop&w=700&q=85" alt="Elektriker bei der Arbeit" class="absolute inset-0 h-full w-full object-cover"/>
      <div class="absolute inset-0 bg-[#2A2E38]/15"></div>
      <div class="absolute bottom-4 left-4 bg-white px-4 py-3 text-base font-bold text-[#2A2E38]">{m.landing_elektrotechnik_name()}</div>
     </div>

     <div class="relative min-h-[205px] overflow-hidden bg-[#DDE5DF] md:min-h-[260px]">
      <img src="https://images.unsplash.com/photo-1416879595882-3373a0480b5b?auto=format&fit=crop&w=700&q=85" alt="Gartenarbeit" class="absolute inset-0 h-full w-full object-cover"/>
      <div class="absolute inset-0 bg-[#2A2E38]/15"></div>
      <div class="absolute bottom-4 left-4 bg-white px-4 py-3 text-base font-bold text-[#2A2E38]">{m.landing_garten_name()}</div>
     </div>
    </div>
   </div>
  </div>

  <div class="mx-auto mt-20 flex max-w-[1440px] flex-wrap items-center justify-between gap-4 border-t border-[#2A2E38]/15 pt-6">
   <span class="text-sm font-bold uppercase tracking-[2px] text-[#777982]">NEXTJOB COMMUNITY</span>
   <span class="text-sm font-bold tracking-[2px] text-[#62AA97]">LOCAL SERVICES / SHKODËR</span>
  </div>
 </section>

 <!-- INTRO -->
 <section class="bg-[#E9EDE7] px-5 py-20 sm:px-8 md:px-[7%] md:py-28">
  <div class="text-sm font-bold uppercase tracking-[2px] text-[#66766A]">{m.landing_about_label()}</div>

  <div class="mt-10 grid gap-12 lg:grid-cols-2 lg:gap-[10%]">
   <div>
    <h2 class="max-w-[700px] text-4xl font-bold leading-tight tracking-[-2px] sm:text-5xl md:text-6xl">
     {m.landing_intro_title1()}
     <span class="block text-[#62AA97]">{m.landing_intro_title2()}</span>
     {m.landing_intro_title3()}
    </h2>
   </div>

   <div class="flex flex-col justify-center">
    <p class="mb-6 text-lg leading-9 text-[#656871] md:text-xl">{m.landing_intro_text1()}</p>
    <p class="mb-8 text-lg leading-9 text-[#656871] md:text-xl">{m.landing_intro_text2()}</p>

    <a href="#how-it-works" class="inline-flex w-fit items-center gap-3 border-b-2 border-[#62AA97] pb-3 text-lg font-bold transition hover:text-[#62AA97]">
     {m.landing_learn_platform()} <ArrowRight size={21}/>
    </a>
   </div>
  </div>
 </section>

 <!-- HOW IT WORKS -->
 <section id="how-it-works" class="px-5 py-20 sm:px-8 md:px-[7%] md:py-28">
  <div class="text-sm font-bold uppercase tracking-[2px] text-[#66766A]">{m.landing_how_label()}</div>

  <div class="mb-14 mt-8 flex flex-col justify-between gap-6 lg:flex-row lg:items-end">
   <h2 class="max-w-[750px] text-4xl font-bold tracking-[-2px] sm:text-5xl md:text-6xl">{m.landing_how_title()}</h2>
   <p class="max-w-[540px] text-lg leading-8 text-[#777982] md:text-xl">{m.landing_how_description()}</p>
  </div>

  <div class="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-4">
   {#each [
    {number:'01',icon:Users,title:m.landing_step1_title(),text:m.landing_step1_text()},
    {number:'02',icon:Search,title:m.search_discover_jobs(),text:m.landing_step2_text()},
    {number:'03',icon:BriefcaseBusiness,title:m.landing_step3_title(),text:m.landing_step3_text()},
    {number:'04',icon:MessageCircle,title:m.landing_step4_title(),text:m.landing_step4_text()}
   ] as step}
    <article class="group border border-[#DCE3DC] bg-white p-7 transition duration-300 hover:-translate-y-1 hover:border-[#62AA97] hover:shadow-[0_15px_35px_rgba(42,46,56,0.09)] md:p-9">
     <div class="flex items-center justify-between">
      <span class="text-base font-bold text-[#62AA97]">{step.number}</span>
      <ArrowUpRight size={22} class="text-[#A8B79E] transition group-hover:text-[#62AA97]"/>
     </div>
     <div class="my-10 flex h-16 w-16 items-center justify-center bg-[#E9EDE7] text-[#527362]">
      <step.icon size={32}/>
     </div>
     <h3 class="mb-4 text-2xl font-bold">{step.title}</h3>
     <p class="text-base leading-8 text-[#777982]">{step.text}</p>
    </article>
   {/each}
  </div>
 </section>

 <!-- CATEGORIES -->
 <section id="categories" class="bg-[#E9EDE7] px-5 py-20 sm:px-8 md:px-[7%] md:py-28">
  <div class="text-sm font-bold uppercase tracking-[2px] text-[#66766A]">{m.landing_categories_label()}</div>

  <div class="mb-14 mt-8 flex flex-col items-start justify-between gap-7 lg:flex-row lg:items-end">
   <div>
    <h2 class="text-4xl font-bold tracking-[-2px] sm:text-5xl md:text-6xl">{m.landing_categories_title()}</h2>
    <p class="mt-5 max-w-[680px] text-lg leading-8 text-[#777982] md:text-xl">{m.landing_categories_text()}</p>
   </div>

   <a href="/jobs" class="inline-flex min-h-[52px] items-center gap-3 border-b-2 border-[#62AA97] text-lg font-bold transition hover:text-[#62AA97]">
    {m.landing_browse_jobs()} <ArrowRight size={21}/>
   </a>
  </div>

  <div class="grid gap-5 sm:grid-cols-2 xl:grid-cols-3">
   {#each categories as category,i}
    <article class="group overflow-hidden border border-[#DCE3DC] bg-white transition duration-300 hover:-translate-y-1 hover:shadow-[0_16px_35px_rgba(42,46,56,0.10)]">
     <div class="relative h-[230px] overflow-hidden bg-[#D8DED6] md:h-[260px]">
      <img src={categoryImages[i % categoryImages.length]} alt={category.name} class="h-full w-full object-cover transition duration-500 group-hover:scale-105"/>
      <div class="absolute inset-0 bg-gradient-to-t from-[#2A2E38]/55 to-transparent"></div>

      <div class="absolute bottom-5 left-5 flex h-14 w-14 items-center justify-center bg-white text-[#2A2E38]">
       {#if categoryIcons[i]}
        <svelte:component this={categoryIcons[i]} size={27}/>
       {/if}
      </div>

      <span class="absolute right-5 top-5 bg-[#2A2E38]/80 px-3 py-2 text-sm font-bold text-white">0{i + 1}</span>
     </div>

     <div class="p-7 md:p-8">
      <h3 class="mb-3 text-2xl font-bold">{category.name}</h3>
      <p class="text-base leading-8 text-[#777982]">{category.description}</p>

      <div class="my-6 flex flex-wrap gap-2">
       {#each category.examples as example}
        <span class="border border-[#DCE3DC] bg-[#F5F1EE] px-3 py-2 text-sm font-medium text-[#5C6D62]">{example}</span>
       {/each}
      </div>

      <a href="/jobs" class="flex min-h-[50px] items-center justify-between border-t border-[#2A2E38]/10 pt-4 text-base font-bold transition hover:text-[#62AA97]">
       {m.search_discover_jobs()} <ArrowUpRight size={21}/>
      </a>
     </div>
    </article>
   {/each}
  </div>
 </section>

 <!-- JOBGEBER -->
 <section id="jobgeber" class="bg-[#2A2E38] px-5 py-20 text-[#F5F1EE] sm:px-8 md:px-[7%] md:py-28">
  <div class="mx-auto grid max-w-[1440px] items-center gap-14 lg:grid-cols-2 lg:gap-[9%]">
   <div class="relative min-h-[420px] overflow-hidden bg-cover bg-center md:min-h-[650px]"
    style="background-image: url('https://images.unsplash.com/photo-1581092160562-40aa08e78837?auto=format&fit=crop&w=1200&q=85')">
    <div class="absolute inset-0 bg-gradient-to-t from-[#202A2F]/70 via-transparent to-transparent"></div>
    <div class="absolute bottom-6 left-6 right-6 border-l-4 border-[#62AA97] bg-[#202A2F]/90 p-6 text-white">
     <span class="text-sm font-bold uppercase tracking-[2px] text-[#A8B79E]">{m.landing_for_employers()}</span>
     <p class="mb-0 mt-3 text-2xl font-bold md:text-3xl">{m.landing_employer_image()}</p>
    </div>
   </div>

   <div>
    <div class="text-sm font-bold uppercase tracking-[2px] text-[#A8B79E]">{m.landing_employer_label()}</div>

    <h2 class="my-8 text-4xl font-bold leading-tight tracking-[-2px] sm:text-5xl md:text-6xl">
     {m.landing_employer_title1()}
     <span class="block text-[#62AA97]">{m.landing_employer_title2()}</span>
    </h2>

    <p class="mb-10 text-lg leading-9 text-[#C0C2C8] md:text-xl">{m.landing_employer_text()}</p>

    <div class="mb-10">
     {#each [
      {title:m.landing_employer_step1(),text:m.landing_employer_step1_text()},
      {title:m.landing_employer_step2(),text:m.landing_employer_step2_text()},
      {title:m.landing_publish_job(),text:m.landing_employer_step3_text()},
      {title:m.landing_employer_step4(),text:m.landing_employer_step4_text()},
      {title:m.landing_employer_step5(),text:m.landing_employer_step5_text()}
     ] as instruction,i}
      <div class="flex gap-5 border-b border-white/15 py-6">
       <span class="pt-1 text-base font-bold text-[#62AA97]">0{i+1}</span>
       <div>
        <h3 class="mb-2 text-xl font-bold">{instruction.title}</h3>
        <p class="m-0 text-base leading-8 text-[#C0C2C8]">{instruction.text}</p>
       </div>
      </div>
     {/each}
    </div>

    <a href="/auth/register" class="inline-flex min-h-[60px] items-center gap-4 bg-[#62AA97] px-8 py-4 text-lg font-bold text-white transition hover:bg-[#A8B79E] hover:text-[#2A2E38]">
     {m.landing_publish_now()} <ArrowUpRight size={22}/>
    </a>
   </div>
  </div>
 </section>

 <!-- JOBNEHMER -->
 <section id="jobnehmer" class="bg-[#F5F1EE] px-5 py-20 sm:px-8 md:px-[7%] md:py-28">
  <div class="mx-auto grid max-w-[1440px] items-center gap-14 lg:grid-cols-2 lg:gap-[9%]">
   <div>
    <div class="text-sm font-bold uppercase tracking-[2px] text-[#66766A]">{m.landing_worker_label()}</div>

    <h2 class="my-8 text-4xl font-bold leading-tight tracking-[-2px] sm:text-5xl md:text-6xl">
     {m.home_pros_title1()}
     <span class="block text-[#62AA97]">{m.landing_worker_title2()}</span>
    </h2>

    <p class="mb-10 text-lg leading-9 text-[#777982] md:text-xl">{m.landing_worker_text()}</p>

    <div class="mb-10">
     {#each [
      {title:m.landing_worker_step1(),text:m.landing_worker_step1_text()},
      {title:m.landing_worker_step2(),text:m.landing_worker_step2_text()},
      {title:m.landing_worker_step3(),text:m.landing_worker_step3_text()},
      {title:m.landing_worker_step4(),text:m.landing_worker_step4_text()},
      {title:m.landing_worker_step5(),text:m.landing_worker_step5_text()}
     ] as instruction,i}
      <div class="flex gap-5 border-b border-[#2A2E38]/10 py-6">
       <span class="pt-1 text-base font-bold text-[#62AA97]">0{i+1}</span>
       <div>
        <h3 class="mb-2 text-xl font-bold">{instruction.title}</h3>
        <p class="m-0 text-base leading-8 text-[#777982]">{instruction.text}</p>
       </div>
      </div>
     {/each}
    </div>

    <a href="/jobs" class="inline-flex min-h-[60px] items-center gap-4 bg-[#2A2E38] px-8 py-4 text-lg font-bold text-white transition hover:bg-[#62AA97]">
     {m.search_discover_jobs()} <ArrowUpRight size={22}/>
    </a>
   </div>

   <div class="relative min-h-[420px] overflow-hidden bg-cover bg-center md:min-h-[650px]"
    style="background-image: url('https://images.unsplash.com/photo-1504307651254-35680f356dfd?auto=format&fit=crop&w=1200&q=85')">
    <div class="absolute inset-0 bg-gradient-to-t from-[#202A2F]/70 via-transparent to-transparent"></div>
    <div class="absolute bottom-6 left-6 right-6 border-l-4 border-[#62AA97] bg-[#202A2F]/90 p-6 text-white">
     <span class="text-sm font-bold uppercase tracking-[2px] text-[#A8B79E]">{m.landing_for_workers()}</span>
     <p class="mb-0 mt-3 text-2xl font-bold md:text-3xl">{m.landing_worker_image()}</p>
    </div>
   </div>
  </div>
 </section>

 <!-- FEATURES -->
 <section class="bg-[#E9EDE7] px-5 py-20 sm:px-8 md:px-[7%] md:py-28">
  <div class="text-sm font-bold uppercase tracking-[2px] text-[#66766A]">{m.landing_features_label()}</div>

  <div class="mb-14 mt-8 flex flex-col justify-between gap-6 lg:flex-row lg:items-end">
   <h2 class="max-w-[750px] text-4xl font-bold tracking-[-2px] sm:text-5xl md:text-6xl">{m.landing_features_title()}</h2>
   <p class="max-w-[550px] text-lg leading-8 text-[#777982] md:text-xl">{m.landing_features_text()}</p>
  </div>

  <div class="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
   {#each [
    {icon:Search,title:m.landing_feature1(),text:m.landing_feature1_text()},
    {icon:Users,title:m.landing_feature2(),text:m.landing_feature2_text()},
    {icon:MessageCircle,title:m.landing_feature3(),text:m.landing_feature3_text()},
    {icon:Star,title:m.landing_feature4(),text:m.landing_feature4_text()},
    {icon:ShieldCheck,title:m.landing_feature5(),text:m.landing_feature5_text()},
    {icon:House,title:m.landing_feature6(),text:m.landing_feature6_text()}
   ] as feature}
    <article class="group border border-[#DCE3DC] bg-white p-8 transition duration-300 hover:-translate-y-1 hover:border-[#62AA97] hover:shadow-[0_15px_35px_rgba(42,46,56,0.08)] md:p-10">
     <div class="flex h-16 w-16 items-center justify-center bg-[#E9EDE7] text-[#527362] transition group-hover:bg-[#62AA97] group-hover:text-white">
      <feature.icon size={31}/>
     </div>
     <h3 class="mt-7 text-2xl font-bold">{feature.title}</h3>
     <p class="mt-3 text-base leading-8 text-[#777982]">{feature.text}</p>
    </article>
   {/each}
  </div>
 </section>

 <!-- FAQ -->
 <section id="faq" class="bg-[#F5F1EE] px-5 py-20 sm:px-8 md:px-[7%] md:py-28">
  <div class="text-sm font-bold uppercase tracking-[2px] text-[#66766A]">{m.landing_faq_label()}</div>

  <div class="mt-10 grid gap-12 lg:grid-cols-[0.75fr_1.25fr] lg:gap-[10%]">
   <div>
    <h2 class="text-4xl font-bold leading-tight tracking-[-2px] sm:text-5xl md:text-6xl">{m.landing_faq_title()}</h2>
    <p class="my-7 text-lg leading-9 text-[#777982] md:text-xl">{m.landing_faq_text()}</p>

    <a href="/auth/register" class="inline-flex items-center gap-3 border-b-2 border-[#62AA97] pb-3 text-lg font-bold transition hover:text-[#62AA97]">
     {m.landing_try_platform()} <ArrowRight size={21}/>
    </a>
   </div>

   <div>
    {#each faqs as faq,i}
     <article class="mb-3 border border-[#DCE3DC] bg-white px-6 transition hover:border-[#A8B79E] md:px-8">
      <button
       class="flex min-h-[80px] w-full cursor-pointer items-center justify-between gap-5 bg-transparent py-6 text-left text-lg font-bold text-[#2A2E38] md:text-xl"
       onclick={() => openFaq = openFaq === i ? null : i}
       aria-expanded={openFaq === i}
      >
       <span>{faq.question}</span>
       <ChevronDown size={23} class={`shrink-0 text-[#62AA97] transition-transform ${openFaq === i ? 'rotate-180' : ''}`}/>
      </button>

      {#if openFaq === i}
       <div class="border-t border-[#DCE3DC] pb-7 pt-5">
        <p class="m-0 text-base leading-8 text-[#777982] md:text-lg">{faq.answer}</p>
       </div>
      {/if}
     </article>
    {/each}
   </div>
  </div>
 </section>

 

</div>


<style>
 .nextjob-landing {
  color: var(--color-charcoal);
  background: var(--color-off-white);
  font-family: var(--font-body);
  font-size: 17px;
 }

 .nextjob-landing :global(h1),
 .nextjob-landing :global(h2),
 .nextjob-landing :global(h3),
 .nextjob-landing :global(h4) {
  font-family: var(--font-display);
  letter-spacing: -0.035em;
 }

 .nextjob-landing :global(h1) {
  font-size: clamp(3.2rem, 6.5vw, 5.5rem);
  line-height: 1.02;
 }

 .nextjob-landing :global(h2) {
  line-height: 1.08;
 }

 .nextjob-landing :global(h3) {
  line-height: 1.2;
 }

 .nextjob-landing :global(p) {
  font-family: var(--font-body);
 }

 .nextjob-landing :global(section) {
  scroll-margin-top: 6rem;
 }

 .nextjob-landing :global(a),
 .nextjob-landing :global(button),
 .nextjob-landing :global(input) {
  font-family: var(--font-body);
 }

 .nextjob-landing :global(a:focus-visible),
 .nextjob-landing :global(button:focus-visible),
 .nextjob-landing :global(input:focus-visible) {
  outline: 3px solid var(--color-fresh);
  outline-offset: 3px;
 }

 .nextjob-landing :global(button),
 .nextjob-landing :global(a[href]) {
  -webkit-tap-highlight-color: transparent;
 }

 .nextjob-landing :global(input[type='search']) {
  min-height: 54px;
  font-size: 1.1rem;
 }

 .nextjob-landing :global(section article) {
  border-radius: 0;
 }

 .nextjob-landing :global(img) {
  display: block;
 }

 @media (max-width: 640px) {
  .nextjob-landing :global(h1) {
   font-size: clamp(2.8rem, 12vw, 4.2rem);
   letter-spacing: -0.045em;
  }

  .nextjob-landing :global(h2) {
   font-size: clamp(2.3rem, 9vw, 3.3rem);
  }

  .nextjob-landing :global(p) {
   line-height: 1.75;
  }
 }

 @media (prefers-reduced-motion: reduce) {
  .nextjob-landing :global(*),
  .nextjob-landing :global(*::before),
  .nextjob-landing :global(*::after) {
   scroll-behavior: auto !important;
   animation-duration: 0.01ms !important;
   animation-iteration-count: 1 !important;
   transition-duration: 0.01ms !important;
  }
 }
</style>
